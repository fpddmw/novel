from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = Path(__file__).with_name("config.json")

DISALLOWED_PREFIXES = [
    "novel_assistant/agent",
    "novel_assistant/skills",
    "novel_assistant/workflows",
    "novel_assistant/reports",
    "novel_assistant/retrieval/index",
    "novel_assistant/context_packs/generated",
    "novel_assistant/context_packs/templates",
    "novel_assistant/context_packs/examples",
    "novel_assistant/tools",
    "novel_assistant/evaluation",
    "novel_assistant/development_plans",
    "novel_assistant/research_workspace",
    "novel_assistant/retrieval/vector_index",
    "设定相关/generated_character_index.md",
    "设定相关/generated_wiki_world_reference.md",
    "第一卷/generated_volume_01_reference.md",
    "第一卷/generated_open_threads.md",
]


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def normalize_path(value: str) -> str:
    return value.replace("\\", "/").strip("/")


def has_prefix(path: str, prefix: str) -> bool:
    path = normalize_path(path)
    prefix = normalize_path(prefix)
    return path == prefix or path.startswith(prefix + "/")


def collect_index_violations(index: dict[str, Any]) -> list[str]:
    violations: list[str] = []
    for doc in index.get("documents", []):
        path = normalize_path(doc.get("path", ""))
        for prefix in DISALLOWED_PREFIXES:
            if has_prefix(path, prefix):
                violations.append(path)
                break
    for chunk in index.get("chunks", []):
        path = normalize_path(chunk.get("path", ""))
        for prefix in DISALLOWED_PREFIXES:
            if has_prefix(path, prefix):
                violations.append(path)
                break
    return sorted(set(violations))


def collect_manifest_violations(manifest: dict[str, Any]) -> list[str]:
    violations: list[str] = []
    for entry in manifest.get("entries", []):
        path = normalize_path(entry.get("path", ""))
        for prefix in DISALLOWED_PREFIXES:
            if has_prefix(path, prefix):
                violations.append(path)
                break
    return sorted(set(violations))


def collect_skill_leaks() -> list[str]:
    leaks: list[str] = []
    for path in (ROOT / "novel_assistant/skills").glob("*/SKILL.md"):
        text = path.read_text(encoding="utf-8-sig", errors="ignore")
        if "novel_assistant/evaluation" in text or "regression_prompts" in text:
            leaks.append(path.relative_to(ROOT).as_posix())
    return leaks


def collect_graph_output_violations(config: dict[str, Any]) -> list[str]:
    violations: list[str] = []
    for key in ("story_graph_nodes_output", "story_graph_edges_output", "manuscript_relation_candidates_output"):
        value = normalize_path(config.get(key, ""))
        if not value:
            violations.append(f"{key}: missing")
            continue
        if not has_prefix(value, "novel_assistant/retrieval/index"):
            violations.append(f"{key}: {value}")
    return violations


def validate() -> dict[str, Any]:
    config = load_json(CONFIG_PATH)
    index = load_json(ROOT / config["index_output"])
    manifest = load_json(ROOT / config.get("vector_manifest_output", "novel_assistant/retrieval/index/vector_manifest.json"))
    config_excludes = [normalize_path(item) for item in config.get("exclude_roots", [])]
    missing_config_excludes = [prefix for prefix in DISALLOWED_PREFIXES if prefix not in config_excludes]
    index_violations = collect_index_violations(index)
    manifest_violations = collect_manifest_violations(manifest)
    skill_leaks = collect_skill_leaks()
    graph_output_violations = collect_graph_output_violations(config)
    ok = not (missing_config_excludes or index_violations or manifest_violations or skill_leaks or graph_output_violations)
    return {
        "ok": ok,
        "missing_config_excludes": missing_config_excludes,
        "index_violations": index_violations,
        "vector_manifest_violations": manifest_violations,
        "skill_leaks": skill_leaks,
        "graph_output_violations": graph_output_violations,
        "stats": {
            "indexed_documents": len(index.get("documents", [])),
            "indexed_chunks": len(index.get("chunks", [])),
            "manifest_entries": len(manifest.get("entries", [])),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate retrieval/test isolation boundaries.")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = validate()
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"isolation ok: {result['ok']}")
        print(f"indexed documents: {result['stats']['indexed_documents']}")
        print(f"indexed chunks: {result['stats']['indexed_chunks']}")
        print(f"manifest entries: {result['stats']['manifest_entries']}")
        for key in ("missing_config_excludes", "index_violations", "vector_manifest_violations", "skill_leaks", "graph_output_violations"):
            values = result[key]
            if values:
                print(f"{key}:")
                for value in values:
                    print(f"  - {value}")
    raise SystemExit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
