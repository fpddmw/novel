from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import build_vector_index
import tool_utils


ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = Path(__file__).with_name("config.json")
DEFAULT_INDEX = "novel_assistant/retrieval/vector_index/local_hash_index.json"


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def ensure_index() -> dict[str, Any]:
    config = load_json(CONFIG_PATH)
    return build_vector_index.load_or_build(config)


def dot(left: dict[str, float], right: dict[str, float]) -> float:
    if len(left) > len(right):
        left, right = right, left
    return sum(value * right.get(key, 0.0) for key, value in left.items())


def search(query: str, top_k: int = 8) -> list[dict[str, Any]]:
    index = ensure_index()
    query_embedding = build_vector_index.embed_text(query, int(index.get("dimensions", 384)))
    scored: list[tuple[float, dict[str, Any]]] = []
    for entry in index.get("entries", []):
        score = dot(query_embedding, entry.get("embedding", {}))
        if score > 0:
            scored.append((score, entry))
    scored.sort(key=lambda item: (-item[0], item[1].get("path", ""), item[1].get("chunk_index", 0)))
    results: list[dict[str, Any]] = []
    for score, entry in scored[:top_k]:
        item = {key: value for key, value in entry.items() if key != "embedding"}
        item["vector_score"] = round(score, 6)
        item["retrieval"] = "vector"
        results.append(item)
    return results


def render_text(results: list[dict[str, Any]]) -> str:
    lines: list[str] = []
    if not results:
        return "No vector hits.\n"
    for index, item in enumerate(results, start=1):
        lines.append(
            f"{index}. score={item['vector_score']} path={item.get('path')} "
            f"chunk={item.get('chunk_index')} title={item.get('title')}"
        )
        text = item.get("text", "").strip().replace("\n", " ")
        lines.append(text[:320] + ("..." if len(text) > 320 else ""))
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Search the local vector cache.")
    parser.add_argument("query", help="Natural-language query.")
    parser.add_argument("--top-k", type=int, default=8)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--output", default=None, help="Optional text report output path.")
    parser.add_argument("--markdown", dest="output", default=None, help="Alias for --output.")
    parser.add_argument("--json-output", default=None, help="Optional JSON report output path.")
    parser.add_argument("--no-write", action="store_true", help="Print report output without writing files.")
    parser.add_argument("--force-rebuild", action="store_true", help="Rebuild the local vector cache before searching.")
    args = parser.parse_args()
    if args.force_rebuild:
        build_vector_index.build()
    results = search(args.query, args.top_k)
    payload = {"query": args.query, "results": results}
    if args.json_output and not args.no_write:
        tool_utils.write_json_if_allowed(tool_utils.resolve_output_path(args.json_output), payload)
    if args.json:
        rendered = json.dumps(payload, ensure_ascii=False, indent=2)
    else:
        rendered = render_text(results)
    if args.output and not args.no_write:
        output = tool_utils.resolve_output_path(args.output)
        tool_utils.write_text_if_allowed(output, rendered)
        print(f"vector search -> {output}")
    else:
        print(rendered)


if __name__ == "__main__":
    main()
