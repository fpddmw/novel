from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from datetime import datetime
from pathlib import Path
from typing import Any

import build_vector_manifest


ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = Path(__file__).with_name("config.json")
DEFAULT_OUTPUT = "novel_assistant/retrieval/vector_index/local_hash_index.json"
DEFAULT_DIMENSIONS = 384


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8-sig")


def ensure_manifest(config: dict[str, Any]) -> dict[str, Any]:
    manifest_path = ROOT / config.get("vector_manifest_output", "novel_assistant/retrieval/index/vector_manifest.json")
    if manifest_path.exists():
        return load_json(manifest_path)
    return build_vector_manifest.build()


def tokenize(text: str) -> list[str]:
    tokens: list[str] = []
    for word in re.findall(r"[A-Za-z0-9_]{2,}", text.lower()):
        tokens.append(word)
    cjk = re.findall(r"[\u4e00-\u9fff]", text)
    tokens.extend(cjk)
    tokens.extend("".join(pair) for pair in zip(cjk, cjk[1:]))
    return tokens


def hash_index(token: str, dimensions: int) -> int:
    digest = hashlib.sha1(token.encode("utf-8")).digest()
    return int.from_bytes(digest[:4], "big") % dimensions


def embed_text(text: str, dimensions: int) -> dict[str, float]:
    counts: dict[int, float] = {}
    for token in tokenize(text):
        index = hash_index(token, dimensions)
        counts[index] = counts.get(index, 0.0) + 1.0
    if not counts:
        return {}
    weighted = {index: math.sqrt(count) for index, count in counts.items()}
    norm = math.sqrt(sum(value * value for value in weighted.values()))
    if norm == 0:
        return {}
    return {str(index): round(value / norm, 6) for index, value in sorted(weighted.items())}


def build(backend: str = "local_hashing", dimensions: int = DEFAULT_DIMENSIONS) -> dict[str, Any]:
    if backend not in {"local_hashing", "local"}:
        raise RuntimeError(
            f"Backend {backend!r} is configured but not available in this lightweight build. "
            "Use local_hashing now, or install and wire LanceDB/Chroma later."
        )
    config = load_json(CONFIG_PATH)
    manifest = ensure_manifest(config)
    entries: list[dict[str, Any]] = []
    for item in manifest.get("entries", []):
        text = item.get("text", "")
        entries.append(
            {
                "chunk_id": item.get("chunk_id"),
                "path": item.get("path"),
                "chunk_index": item.get("chunk_index"),
                "title": item.get("title"),
                "text": text,
                "text_sha1": item.get("text_sha1"),
                "tags": item.get("tags", []),
                "entities": item.get("entities", []),
                "embedding": embed_text(text, dimensions),
            }
        )
    index = {
        "schema_version": "0.1",
        "built_at": datetime.now().isoformat(timespec="seconds"),
        "backend": "local_hashing",
        "dimensions": dimensions,
        "source_manifest": config.get("vector_manifest_output", "novel_assistant/retrieval/index/vector_manifest.json"),
        "source_manifest_built_at": manifest.get("built_at"),
        "truth_boundary": "Derived vector cache. Rebuild from vector_manifest.json or search_index.json; do not treat as canon.",
        "entries": entries,
        "stats": {"chunks": len(entries), "non_empty_embeddings": sum(1 for entry in entries if entry["embedding"])},
    }
    output = ROOT / config.get("vector_index_output", DEFAULT_OUTPUT)
    write_json(output, index)
    return index


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a lightweight local vector cache.")
    parser.add_argument("--backend", default="local_hashing", help="Vector backend. Currently supported: local_hashing.")
    parser.add_argument("--dimensions", type=int, default=DEFAULT_DIMENSIONS)
    args = parser.parse_args()
    built = build(args.backend, args.dimensions)
    output_path = ROOT / load_json(CONFIG_PATH).get("vector_index_output", DEFAULT_OUTPUT)
    print(
        f"vector index {built['stats']['chunks']} chunks, "
        f"{built['stats']['non_empty_embeddings']} embedded -> {output_path}"
    )


if __name__ == "__main__":
    main()
