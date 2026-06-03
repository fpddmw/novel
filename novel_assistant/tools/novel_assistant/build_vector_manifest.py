from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any

import build_index


ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = Path(__file__).with_name("config.json")
DEFAULT_OUTPUT = "novel_assistant/retrieval/index/vector_manifest.json"


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8-sig")


def sha1_text(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def ensure_search_index(config: dict[str, Any]) -> dict[str, Any]:
    index_path = ROOT / config["index_output"]
    if index_path.exists():
        return load_json(index_path)
    return build_index.build()


def build() -> dict[str, Any]:
    config = load_json(CONFIG_PATH)
    index = ensure_search_index(config)
    entries: list[dict[str, Any]] = []
    for chunk in index.get("chunks", []):
        text = chunk.get("text", "")
        entries.append(
            {
                "chunk_id": chunk.get("id"),
                "path": chunk.get("path"),
                "chunk_index": chunk.get("chunk_index"),
                "title": chunk.get("title"),
                "text": text,
                "text_sha1": sha1_text(text),
                "tags": chunk.get("tags", []),
                "entities": chunk.get("entities", []),
            }
        )

    manifest = {
        "schema_version": "0.1",
        "built_at": datetime.now().isoformat(timespec="seconds"),
        "source_index": config["index_output"],
        "source_index_built_at": index.get("built_at"),
        "truth_boundary": "Manifest for a rebuildable vector cache. Embeddings must be regenerated from this manifest or the JSON search index; neither is a truth source.",
        "vector_store_status": "manifest_ready",
        "embedding_provider": None,
        "entries": entries,
        "stats": {"chunks": len(entries)},
    }
    output = ROOT / config.get("vector_manifest_output", DEFAULT_OUTPUT)
    write_json(output, manifest)
    return manifest


if __name__ == "__main__":
    built = build()
    output_path = ROOT / load_json(CONFIG_PATH).get("vector_manifest_output", DEFAULT_OUTPUT)
    print(f"vector manifest {built['stats']['chunks']} chunks -> {output_path}")
