from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

import tool_utils


ROOT = tool_utils.ROOT
CONFIG_PATH = tool_utils.CONFIG_PATH
DEFAULT_WIKI_ROOT = "novel_assistant/knowledge_base/wiki"
DEFAULT_PAGES_OUTPUT = "novel_assistant/retrieval/index/wiki_pages.jsonl"
DEFAULT_LINKS_OUTPUT = "novel_assistant/retrieval/index/wiki_links.jsonl"
REQUIRED_FIELDS = {"id", "title", "kind", "status", "scope"}
WIKI_LINK_PATTERN = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|([^\]]+))?\]\]")


def load_json(path: Path) -> Any:
    return tool_utils.load_json(path)


def normalize_path(value: str) -> str:
    return tool_utils.normalize_path(value)


def rel(path: Path) -> str:
    return tool_utils.rel(path)


def stable_hash(*parts: Any) -> str:
    raw = "\u241f".join(str(part) for part in parts).encode("utf-8")
    return hashlib.sha1(raw).hexdigest()[:16]


def jsonl_read(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def jsonl_write(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows)
    path.write_text(text + ("\n" if text else ""), encoding="utf-8-sig")


def strip_quotes(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def parse_scalar(value: str) -> Any:
    value = value.strip()
    if value == "":
        return ""
    if value in {"true", "True"}:
        return True
    if value in {"false", "False"}:
        return False
    if value in {"null", "None"}:
        return None
    if value.startswith("[") and value.endswith("]"):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            inner = value[1:-1].strip()
            if not inner:
                return []
            return [strip_quotes(part.strip()) for part in inner.split(",")]
    return strip_quotes(value)


def parse_frontmatter_block(block: str) -> dict[str, Any]:
    meta: dict[str, Any] = {}
    current_list_key: str | None = None
    for raw_line in block.splitlines():
        line = raw_line.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if current_list_key and line.lstrip().startswith("- "):
            meta.setdefault(current_list_key, []).append(parse_scalar(line.lstrip()[2:]))
            continue
        current_list_key = None
        if ":" not in line:
            continue
        key, raw_value = line.split(":", 1)
        key = key.strip()
        raw_value = raw_value.strip()
        if raw_value == "":
            meta[key] = []
            current_list_key = key
        else:
            meta[key] = parse_scalar(raw_value)
    return meta


def split_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    if not text.startswith("---"):
        return {}, text
    match = re.match(r"^---\s*\n(.*?)\n---\s*(?:\n|$)(.*)$", text, re.DOTALL)
    if not match:
        return {}, text
    return parse_frontmatter_block(match.group(1)), match.group(2)


def force_list(value: Any) -> list[str]:
    if value is None or value == "":
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    return [str(value).strip()]


def markdown_title(body: str, fallback: str) -> str:
    for line in body.splitlines():
        match = re.match(r"^#\s+(.+?)\s*$", line)
        if match:
            return match.group(1).strip()
    return fallback


def markdown_headings(body: str) -> list[dict[str, Any]]:
    headings: list[dict[str, Any]] = []
    for line_number, line in enumerate(body.splitlines(), 1):
        match = re.match(r"^(#{1,4})\s+(.+?)\s*$", line)
        if match:
            headings.append(
                {
                    "level": len(match.group(1)),
                    "title": match.group(2).strip(),
                    "line": line_number,
                }
            )
    return headings


def clean_markdown(value: str) -> str:
    value = re.sub(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|([^\]]+))?\]\]", lambda m: m.group(2) or m.group(1), value)
    value = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", value)
    value = re.sub(r"[`*_>#-]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def first_paragraph(body: str, limit: int = 260) -> str:
    paragraphs = re.split(r"\n\s*\n", body)
    for paragraph in paragraphs:
        if re.match(r"^\s*#{1,6}\s+", paragraph):
            continue
        clean = clean_markdown(paragraph)
        if not clean or clean.startswith("---"):
            continue
        if len(clean) <= limit:
            return clean
        return clean[: limit - 1].rstrip() + "…"
    return ""


def extract_body_links(body: str) -> list[dict[str, Any]]:
    links: list[dict[str, Any]] = []
    for match in WIKI_LINK_PATTERN.finditer(body):
        target = match.group(1).strip()
        label = (match.group(2) or target).strip()
        context_start = max(0, match.start() - 80)
        context_end = min(len(body), match.end() + 80)
        links.append(
            {
                "target": target,
                "label": label,
                "source_field": "body",
                "context": clean_markdown(body[context_start:context_end]),
                "position": match.start(),
            }
        )
    return links


def page_from_file(path: Path, wiki_root: Path) -> tuple[dict[str, Any] | None, list[str]]:
    text = path.read_text(encoding="utf-8-sig")
    meta, body = split_frontmatter(text)
    errors: list[str] = []
    missing = sorted(REQUIRED_FIELDS - set(meta))
    if missing:
        errors.append(f"{rel(path)} missing frontmatter fields: {', '.join(missing)}")
        return None, errors
    page_id = str(meta.get("id", "")).strip()
    title = str(meta.get("title", "")).strip() or markdown_title(body, path.stem)
    if not page_id:
        errors.append(f"{rel(path)} has empty id")
        return None, errors
    page = {
        "id": page_id,
        "title": title,
        "kind": str(meta.get("kind", "")).strip(),
        "status": str(meta.get("status", "")).strip(),
        "scope": str(meta.get("scope", "")).strip(),
        "path": rel(path),
        "wiki_section": path.parent.relative_to(wiki_root).as_posix() if path.parent != wiki_root else ".",
        "aliases": force_list(meta.get("aliases")),
        "tags": force_list(meta.get("tags")),
        "links": force_list(meta.get("links")),
        "source_refs": force_list(meta.get("source_refs")),
        "canon_layer": str(meta.get("canon_layer", "")).strip(),
        "updated": str(meta.get("updated", "")).strip() or datetime.fromtimestamp(path.stat().st_mtime).isoformat(timespec="seconds"),
        "summary": first_paragraph(body),
        "headings": markdown_headings(body),
        "text": body.strip(),
        "body_sha1": hashlib.sha1(body.encode("utf-8")).hexdigest(),
    }
    return page, errors


def iter_wiki_files(config: dict[str, Any]) -> list[Path]:
    wiki_root = ROOT / normalize_path(config.get("wiki_root", DEFAULT_WIKI_ROOT))
    if not wiki_root.exists():
        return []
    return sorted(path for path in wiki_root.rglob("*.md") if path.is_file())


def build_links(pages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_id = {page["id"]: page for page in pages}
    by_stem = {Path(page["path"]).stem: page for page in pages}
    links: list[dict[str, Any]] = []
    for page in pages:
        raw_links: list[dict[str, Any]] = []
        for target in page.get("links", []):
            raw_links.append(
                {
                    "target": target,
                    "label": target,
                    "source_field": "frontmatter.links",
                    "context": "",
                    "position": None,
                }
            )
        raw_links.extend(extract_body_links(page.get("text", "")))
        for index, raw in enumerate(raw_links):
            target = normalize_path(str(raw.get("target", "")))
            target_page = by_id.get(target) or by_stem.get(Path(target).stem)
            target_id = target_page["id"] if target_page else None
            links.append(
                {
                    "id": "wiki_link_" + stable_hash(page["id"], target, raw.get("source_field"), index),
                    "source_id": page["id"],
                    "source_title": page["title"],
                    "source_path": page["path"],
                    "target": target,
                    "target_id": target_id,
                    "target_title": target_page["title"] if target_page else "",
                    "target_path": target_page["path"] if target_page else "",
                    "target_exists": target_page is not None,
                    "label": raw.get("label", target),
                    "source_field": raw.get("source_field", "body"),
                    "context": raw.get("context", ""),
                    "position": raw.get("position"),
                }
            )
    return links


def output_paths(config: dict[str, Any]) -> tuple[Path, Path]:
    pages_output = ROOT / normalize_path(config.get("wiki_index_output", DEFAULT_PAGES_OUTPUT))
    links_output = ROOT / normalize_path(config.get("wiki_links_output", DEFAULT_LINKS_OUTPUT))
    return pages_output, links_output


def load_or_build(config: dict[str, Any] | None = None) -> dict[str, Any]:
    config = config or load_json(CONFIG_PATH)
    pages_output, links_output = output_paths(config)
    source_paths = iter_wiki_files(config)
    if pages_output.exists() and links_output.exists() and tool_utils.cache_meta_is_fresh(
        pages_output,
        source_paths,
        tool_paths=tool_utils.iter_tool_files(),
    ):
        pages = jsonl_read(pages_output)
        links = jsonl_read(links_output)
        meta = tool_utils.read_cache_meta(pages_output) or {}
        return {
            "schema_version": "0.1",
            "built_at": meta.get("built_at", "unknown"),
            "pages_output": rel(pages_output),
            "links_output": rel(links_output),
            "source_fingerprint": meta.get("source_fingerprint"),
            "tool_fingerprint": meta.get("tool_fingerprint"),
            "pages": pages,
            "links": links,
            "stats": {"pages": len(pages), "links": len(links), "broken_links": len([link for link in links if not link.get("target_exists")])},
        }
    return build(config)


def build(config: dict[str, Any] | None = None) -> dict[str, Any]:
    config = config or load_json(CONFIG_PATH)
    wiki_root = ROOT / normalize_path(config.get("wiki_root", DEFAULT_WIKI_ROOT))
    source_paths = iter_wiki_files(config)
    pages: list[dict[str, Any]] = []
    errors: list[str] = []
    for path in source_paths:
        page, page_errors = page_from_file(path, wiki_root)
        errors.extend(page_errors)
        if page:
            pages.append(page)
    pages.sort(key=lambda item: (item.get("scope", ""), item.get("kind", ""), item.get("id", "")))
    links = build_links(pages)
    pages_output, links_output = output_paths(config)
    jsonl_write(pages_output, pages)
    jsonl_write(links_output, links)
    source_fingerprint = tool_utils.source_fingerprint(source_paths)
    tool_utils.write_cache_meta(
        pages_output,
        source_paths=source_paths,
        tool_paths=tool_utils.iter_tool_files(),
        extra={"secondary_outputs": [rel(links_output)]},
    )
    return {
        "schema_version": "0.1",
        "built_at": datetime.now().isoformat(timespec="seconds"),
        "root": str(ROOT),
        "wiki_root": rel(wiki_root) if wiki_root.exists() else normalize_path(config.get("wiki_root", DEFAULT_WIKI_ROOT)),
        "truth_boundary": "Wiki Markdown pages are human-readable source material. These JSONL files are rebuildable caches and must not be edited by hand.",
        "pages_output": rel(pages_output),
        "links_output": rel(links_output),
        "source_fingerprint": source_fingerprint,
        "tool_fingerprint": tool_utils.tool_fingerprint(),
        "pages": pages,
        "links": links,
        "errors": errors,
        "stats": {"pages": len(pages), "links": len(links), "broken_links": len([link for link in links if not link.get("target_exists")])},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the Markdown Wiki index and explicit Wiki link cache.")
    parser.add_argument("--json", action="store_true", help="Print build stats as JSON.")
    args = parser.parse_args()
    result = build()
    if args.json:
        print(json.dumps({k: v for k, v in result.items() if k not in {"pages", "links"}}, ensure_ascii=False, indent=2))
    else:
        print(
            f"wiki index: {result['stats']['pages']} pages, "
            f"{result['stats']['links']} links, {result['stats']['broken_links']} broken -> "
            f"{result['pages_output']}; {result['links_output']}"
        )
        for error in result.get("errors", []):
            print(f"warning: {error}")


if __name__ == "__main__":
    main()
