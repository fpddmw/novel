from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any

import build_index
import tool_utils


ROOT = tool_utils.ROOT
CONFIG_PATH = tool_utils.CONFIG_PATH
DEFAULT_OUTPUT = "novel_assistant/retrieval/index/vector_manifest.json"


def load_json(path: Path) -> Any:
    return tool_utils.load_json(path)


def write_json(path: Path, value: Any) -> None:
    tool_utils.write_json(path, value)


def sha1_text(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def ensure_search_index(config: dict[str, Any]) -> dict[str, Any]:
    return build_index.load_or_build(config)


def manifest_is_fresh(manifest: dict[str, Any], index: dict[str, Any]) -> bool:
    return (
        tool_utils.fingerprint_matches(
            manifest.get("source_index_fingerprint"),
            index.get("source_fingerprint"),
        )
        and tool_utils.fingerprint_matches(
            manifest.get("tool_fingerprint"),
            tool_utils.tool_fingerprint(),
        )
    )


def load_or_build(config: dict[str, Any] | None = None) -> dict[str, Any]:
    config = config or load_json(CONFIG_PATH)
    index = ensure_search_index(config)
    output = ROOT / config.get("vector_manifest_output", DEFAULT_OUTPUT)
    if output.exists():
        manifest = load_json(output)
        if manifest_is_fresh(manifest, index):
            return manifest
    return build()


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
        "source_index_fingerprint": index.get("source_fingerprint"),
        "tool_fingerprint": tool_utils.tool_fingerprint(),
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
