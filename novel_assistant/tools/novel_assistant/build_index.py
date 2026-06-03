from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = Path(__file__).with_name("config.json")
SUPPORTED_SUFFIXES = {".md", ".json", ".yaml", ".yml"}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def normalize_path(value: str) -> str:
    return value.replace("\\", "/").strip("/")


def is_excluded(path: Path, config: dict[str, Any]) -> bool:
    relative = rel(path)
    for item in config.get("exclude_roots", []):
        prefix = normalize_path(item)
        if relative == prefix or relative.startswith(prefix + "/"):
            return True
    return False


def iter_source_files(config: dict[str, Any]) -> list[Path]:
    files: list[Path] = []
    seen: set[Path] = set()
    for item in config.get("source_roots", []):
        root = ROOT / item
        candidates: list[Path]
        if root.is_file():
            candidates = [root]
        elif root.is_dir():
            candidates = [p for p in root.rglob("*") if p.is_file()]
        else:
            continue

        for path in candidates:
            if path.suffix.lower() not in SUPPORTED_SUFFIXES:
                continue
            if is_excluded(path, config):
                continue
            resolved = path.resolve()
            if resolved not in seen:
                seen.add(resolved)
                files.append(path)
    return sorted(files, key=lambda p: rel(p))


def flatten_json(value: Any, prefix: str = "") -> str:
    parts: list[str] = []
    if isinstance(value, dict):
        for key, item in value.items():
            label = f"{prefix}.{key}" if prefix else str(key)
            parts.append(label)
            parts.append(flatten_json(item, label))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            parts.append(flatten_json(item, f"{prefix}[{index}]"))
    elif value is not None:
        parts.append(str(value))
    return "\n".join(part for part in parts if part)


def read_for_index(path: Path) -> str:
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".json":
        try:
            return flatten_json(json.loads(text))
        except json.JSONDecodeError:
            return text
    return text


def load_source_tags(config: dict[str, Any]) -> dict[str, list[str]]:
    registry_path = ROOT / config["source_registry"]
    if not registry_path.exists():
        return {}
    registry = load_json(registry_path)
    tags: dict[str, list[str]] = {}

    def item_path(item: Any) -> str:
        if isinstance(item, dict):
            return normalize_path(item.get("path", ""))
        return normalize_path(str(item))

    def item_tags(item: Any, default_tags: list[str]) -> list[str]:
        if not isinstance(item, dict):
            return default_tags
        values = list(default_tags)
        values.extend(
            [
                item.get("type", ""),
                item.get("trust", ""),
                item.get("canon_layer", ""),
                item.get("canon_status", ""),
                item.get("index_policy", ""),
            ]
        )
        values.extend(item.get("tags", []))
        return [value for value in values if value]

    for item in registry.get("canonical_sources", []):
        path = item_path(item)
        tags[path] = item_tags(item, ["canonical_source"])
    for item in registry.get("knowledge_cards", []):
        path = item_path(item)
        tags[path] = item_tags(item, ["knowledge_card"])
    return tags


def load_entities(config: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    data = load_json(ROOT / config["entity_dictionary"])
    flat: list[dict[str, Any]] = []
    for group in ("characters", "factions", "locations", "terms"):
        for item in data.get(group, []):
            names = [item.get("name", "")]
            names.extend(item.get("aliases", []))
            flat.append(
                {
                    "group": group,
                    "id": item.get("id", item.get("name", "")),
                    "name": item.get("name", ""),
                    "aliases": [name for name in names if name],
                    "tags": item.get("tags", []),
                }
            )
    return data, flat


def load_wiki_meta(config: dict[str, Any]) -> dict[str, dict[str, Any]]:
    try:
        import build_wiki_index
    except ImportError:
        return {}
    wiki = build_wiki_index.load_or_build(config)
    return {normalize_path(page.get("path", "")): page for page in wiki.get("pages", [])}


def detect_entities(text: str, flat_entities: list[dict[str, Any]]) -> list[dict[str, str]]:
    hits: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for entity in flat_entities:
        for alias in entity["aliases"]:
            if alias and alias in text:
                key = (entity["id"], alias)
                if key not in seen:
                    seen.add(key)
                    hits.append(
                        {
                            "id": entity["id"],
                            "name": entity["name"],
                            "alias": alias,
                            "group": entity["group"],
                        }
                    )
    return hits


def base_tags(path: Path, source_tags: dict[str, list[str]], wiki_meta: dict[str, dict[str, Any]]) -> list[str]:
    relative = rel(path)
    tags = list(source_tags.get(relative, []))
    page = wiki_meta.get(relative)
    if page:
        tags.extend(
            [
                "wiki",
                page.get("kind", ""),
                page.get("status", ""),
                page.get("scope", ""),
                page.get("wiki_section", ""),
            ]
        )
        tags.extend(page.get("tags", []))
    parts = Path(relative).parts
    for part in parts[:4]:
        tags.append(part)
    if path.suffix.lower() == ".md":
        tags.append("markdown")
    elif path.suffix.lower() == ".json":
        tags.append("json")
    return sorted(set(tag for tag in tags if tag))


def split_chunks(path: Path, text: str, max_chars: int) -> list[dict[str, Any]]:
    if not text.strip():
        return []

    chunks: list[dict[str, Any]] = []
    current_title = Path(path).stem
    buffer: list[str] = []

    def flush() -> None:
        nonlocal buffer
        content = "\n".join(buffer).strip()
        if not content:
            buffer = []
            return
        while len(content) > max_chars:
            cut = content.rfind("\n\n", 0, max_chars)
            if cut < max_chars // 2:
                cut = max_chars
            piece = content[:cut].strip()
            chunks.append({"title": current_title, "text": piece})
            content = content[cut:].strip()
        if content:
            chunks.append({"title": current_title, "text": content})
        buffer = []

    for line in text.splitlines():
        heading = re.match(r"^(#{1,4})\s+(.+?)\s*$", line)
        if heading:
            flush()
            current_title = heading.group(2)
            buffer.append(line)
            continue
        buffer.append(line)
        if sum(len(part) for part in buffer) > max_chars:
            flush()
    flush()
    return chunks


def stable_id(path: Path, index: int, text: str) -> str:
    raw = f"{rel(path)}:{index}:{text[:80]}".encode("utf-8")
    return hashlib.sha1(raw).hexdigest()[:16]


def build() -> dict[str, Any]:
    config = load_json(CONFIG_PATH)
    source_tags = load_source_tags(config)
    wiki_meta = load_wiki_meta(config)
    entity_data, flat_entities = load_entities(config)
    max_chars = int(config.get("chunk_chars", 1200))

    documents: list[dict[str, Any]] = []
    chunks: list[dict[str, Any]] = []

    for path in iter_source_files(config):
        text = read_for_index(path)
        tags = base_tags(path, source_tags, wiki_meta)
        doc_entities = detect_entities(text, flat_entities)
        document = {
            "path": rel(path),
            "suffix": path.suffix.lower(),
            "chars": len(text),
            "tags": tags,
            "entities": doc_entities,
        }
        page = wiki_meta.get(rel(path))
        if page:
            document["wiki"] = {
                "id": page.get("id"),
                "title": page.get("title"),
                "kind": page.get("kind"),
                "status": page.get("status"),
                "scope": page.get("scope"),
                "aliases": page.get("aliases", []),
            }
        documents.append(document)

        for chunk_index, chunk in enumerate(split_chunks(path, text, max_chars)):
            chunk_entities = detect_entities(chunk["text"], flat_entities)
            entity_tags: list[str] = []
            for hit in chunk_entities:
                for entity in flat_entities:
                    if entity["id"] == hit["id"]:
                        entity_tags.extend(entity.get("tags", []))
                        break
            chunk_tags = sorted(set(tags + entity_tags))
            chunks.append(
                {
                    "id": stable_id(path, chunk_index, chunk["text"]),
                    "path": rel(path),
                    "chunk_index": chunk_index,
                    "title": chunk["title"],
                    "text": chunk["text"],
                    "tags": chunk_tags,
                    "entities": chunk_entities,
                }
            )

    index = {
        "schema_version": "0.1",
        "built_at": datetime.now().isoformat(timespec="seconds"),
        "root": str(ROOT),
        "documents": documents,
        "chunks": chunks,
        "entity_dictionary": entity_data,
        "stats": {"documents": len(documents), "chunks": len(chunks)},
    }
    output = ROOT / config["index_output"]
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8-sig")
    return index


if __name__ == "__main__":
    built = build()
    output_path = ROOT / load_json(CONFIG_PATH)["index_output"]
    print(
        f"indexed {built['stats']['documents']} documents, "
        f"{built['stats']['chunks']} chunks -> {output_path}"
    )
