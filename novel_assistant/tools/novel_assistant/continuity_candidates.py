from __future__ import annotations

import argparse
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

import build_canon_relations
import build_index
import tool_utils


ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = Path(__file__).with_name("config.json")
DEFAULT_REPORT = ROOT / "novel_assistant/reports/continuity_candidates/last_continuity_candidates.md"

TEMPORARY_MARKERS = [
    "temporary",
    "pending",
    "generated",
    "sample-only",
    "样张",
    "临时",
    "生成",
    "测试",
    "回归",
    "one-off",
]

PLANNING_TYPES = {"draft_outline", "placeholder_draft", "chapter_plan", "volume_outline"}
STRONG_STATUSES = {"stable", "current_draft"}
PLANNING_STATUSES = {"planned", "outline_draft"}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def normalize_path(value: str) -> str:
    return value.replace("\\", "/").strip("/")


def add_candidate(
    candidates: list[dict[str, Any]],
    *,
    kind: str,
    severity: str,
    title: str,
    evidence: list[str],
    why: str,
    suggestion: str,
) -> None:
    candidates.append(
        {
            "kind": kind,
            "severity": severity,
            "title": title,
            "evidence": evidence,
            "why": why,
            "suggestion": suggestion,
        }
    )


def iter_registry_items(registry: dict[str, Any]) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for section in ("canonical_sources", "knowledge_cards"):
        for item in registry.get(section, []):
            if isinstance(item, dict):
                copy = dict(item)
                copy["_registry_section"] = section
                items.append(copy)
    return items


def check_registry_paths(candidates: list[dict[str, Any]], registry: dict[str, Any], limit: int) -> None:
    missing = []
    for item in iter_registry_items(registry):
        path_value = normalize_path(item.get("path", ""))
        if path_value and not (ROOT / path_value).exists():
            missing.append(path_value)
    if missing:
        add_candidate(
            candidates,
            kind="source_registry_missing_path",
            severity="medium",
            title="Source registry paths do not resolve",
            evidence=missing[:limit],
            why="A source registry entry that no longer resolves can weaken tags, source traceability, and relation-section extraction.",
            suggestion="Check whether the path moved, was renamed, or was encoded incorrectly; fix the registry entry, not the derived index.",
        )


def check_excluded_index_entries(candidates: list[dict[str, Any]], config: dict[str, Any], index: dict[str, Any]) -> None:
    excluded = [normalize_path(item) for item in config.get("exclude_roots", [])]
    hits = []
    for doc in index.get("documents", []):
        path = normalize_path(doc.get("path", ""))
        if any(path == root or path.startswith(root + "/") for root in excluded):
            hits.append(path)
    if hits:
        add_candidate(
            candidates,
            kind="excluded_material_indexed",
            severity="high",
            title="Excluded support material entered the search index",
            evidence=hits[:20],
            why="Agent/runtime docs, reports, generated packs, tools, and tests must not become retrieval truth.",
            suggestion="Update config exclude_roots or source_roots, then rebuild the index.",
        )


def check_registry_status_mismatch(candidates: list[dict[str, Any]], registry: dict[str, Any]) -> None:
    hits = []
    for item in iter_registry_items(registry):
        source_type = item.get("type", "")
        status = item.get("canon_status", "")
        if source_type in PLANNING_TYPES and status in STRONG_STATUSES:
            hits.append(f"{item.get('path')} type={source_type} status={status}")
        if item.get("index_policy") == "trusted_source" and status in {"temporary", "pending_confirmation"}:
            hits.append(f"{item.get('path')} status={status} index_policy=trusted_source")
    if hits:
        add_candidate(
            candidates,
            kind="status_source_type_mismatch",
            severity="medium",
            title="Source type and canon status may be mismatched",
            evidence=hits[:20],
            why="Planning, temporary, or pending material should be visible as material, not hardened into current or stable truth.",
            suggestion="Adjust canon_status or type in sources.json after checking the source file's real role.",
        )


def check_alias_collisions(candidates: list[dict[str, Any]], entities: dict[str, Any]) -> None:
    aliases: dict[str, list[str]] = defaultdict(list)
    for group in ("characters", "factions", "locations", "terms"):
        for item in entities.get(group, []):
            item_id = item.get("id", item.get("name", ""))
            names = [item.get("name", "")]
            names.extend(item.get("aliases", []))
            for name in names:
                if name:
                    aliases[name].append(f"{group}:{item_id}")
    collisions = [f"{alias} -> {', '.join(ids)}" for alias, ids in aliases.items() if len(set(ids)) > 1]
    if collisions:
        add_candidate(
            candidates,
            kind="entity_alias_collision",
            severity="medium",
            title="One name or alias points to multiple entities",
            evidence=collisions[:20],
            why="The same surface name can make retrieval attach relationship or continuity load to the wrong node.",
            suggestion="Confirm whether these are the same entity, a deliberate ambiguity, or aliases that should be narrowed.",
        )


def check_temporary_markers(candidates: list[dict[str, Any]]) -> None:
    hits = []
    kb_root = ROOT / "novel_assistant/knowledge_base"
    for path in kb_root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".json", ".md", ".yaml", ".yml"}:
            continue
        text = path.read_text(encoding="utf-8-sig", errors="ignore")
        lowered = text.lower()
        if any(marker.lower() in lowered for marker in TEMPORARY_MARKERS):
            if '"canon_status": "temporary"' in lowered or '"canon_status": "pending_confirmation"' in lowered:
                continue
            hits.append(rel(path))
    if hits:
        add_candidate(
            candidates,
            kind="temporary_marker_in_knowledge_base",
            severity="low",
            title="Knowledge-base file contains temporary or generated-material markers",
            evidence=hits[:20],
            why="This is only a candidate: the marker may be policy text, but it can also signal sample or test material leaking into canon.",
            suggestion="Inspect the file and either remove the temporary detail or mark it with the correct non-stable status outside canon.",
        )


def check_chapter_status_mismatch(candidates: list[dict[str, Any]]) -> None:
    paths = {
        "knowledge": ROOT / "novel_assistant/knowledge_base/knowledge_boundaries/volume_01.json",
        "positions": ROOT / "novel_assistant/knowledge_base/timeline_positions/volume_01.json",
    }
    if not all(path.exists() for path in paths.values()):
        return
    chapter_statuses: dict[Any, dict[str, str]] = defaultdict(dict)
    for label, path in paths.items():
        data = load_json(path)
        for chapter in data.get("chapters", []):
            chapter_statuses[chapter.get("chapter")][label] = chapter.get("status", "")
    hits = []
    for chapter, statuses in sorted(chapter_statuses.items()):
        if len(set(status for status in statuses.values() if status)) > 1:
            hits.append(f"chapter {chapter}: {statuses}")
    if hits:
        add_candidate(
            candidates,
            kind="chapter_status_mismatch",
            severity="medium",
            title="Knowledge boundary and position status differ for the same chapter",
            evidence=hits,
            why="Knowledge state and physical position usually share the same manuscript/planning boundary unless a file is lagging.",
            suggestion="Check the chapter's real source status, then align the weaker card or note the intentional difference.",
        )


def check_relation_status_edges(candidates: list[dict[str, Any]], relations: dict[str, Any]) -> None:
    source_conflicts = []
    unresolved_targets = []
    mixed_edges: dict[tuple[str, str], set[str]] = defaultdict(set)
    for assertion in relations.get("assertions", []):
        status = assertion.get("canon_status", "")
        source_status = (assertion.get("source_metadata") or {}).get("canon_status")
        source_type = (assertion.get("source_metadata") or {}).get("type")
        if status in STRONG_STATUSES and source_status in PLANNING_STATUSES:
            source_conflicts.append(
                f"{assertion.get('source_path')} {assertion.get('source_field')} assertion={status} source={source_status}"
            )
        if status in STRONG_STATUSES and source_type in PLANNING_TYPES:
            source_conflicts.append(
                f"{assertion.get('source_path')} {assertion.get('source_field')} assertion={status} source_type={source_type}"
            )
        object_subject = assertion.get("object_subject") or {}
        if object_subject.get("id", "").startswith("entity_") and status == "stable":
            unresolved_targets.append(
                f"{assertion.get('subject', {}).get('name')} -> {object_subject.get('name')} at {assertion.get('source_path')}:{assertion.get('source_field')}"
            )
        subject_id = assertion.get("subject", {}).get("id")
        for linked in assertion.get("object_entities", []):
            key = tuple(sorted([subject_id or "", linked.get("id", "")]))
            if all(key):
                mixed_edges[key].add(f"{status}/{assertion.get('canon_layer')}/{assertion.get('predicate')}")
    if source_conflicts:
        add_candidate(
            candidates,
            kind="assertion_source_status_mismatch",
            severity="medium",
            title="Assertion strength may exceed its source status",
            evidence=source_conflicts[:20],
            why="A relation derived from planning material should not silently become stable or current-draft truth.",
            suggestion="Check the source card field and relation builder mapping before treating it as a boundary.",
        )
    if unresolved_targets:
        add_candidate(
            candidates,
            kind="unresolved_relationship_target",
            severity="low",
            title="Stable relationship points to a name outside the entity dictionary",
            evidence=unresolved_targets[:20],
            why="The relation can still be valid, but unresolved names reduce cross-file recall and conflict detection.",
            suggestion="Add a confirmed entity alias only if the target is a durable project node.",
        )
    overloaded = [
        f"{pair[0]} <-> {pair[1]}: {', '.join(sorted(values))}"
        for pair, values in mixed_edges.items()
        if len(values) >= 4
    ]
    if overloaded:
        add_candidate(
            candidates,
            kind="overloaded_relation_node",
            severity="low",
            title="A relation pair carries several different statuses or functions",
            evidence=overloaded[:20],
            why="This may be legitimate development, or it may mean one node is doing too many incompatible jobs.",
            suggestion="Inspect before merging, splitting, or hardening the relationship.",
        )


def build_candidates(limit: int) -> dict[str, Any]:
    config = load_json(CONFIG_PATH)
    registry = load_json(ROOT / config["source_registry"])
    index = build_index.load_or_build(config)
    entities = load_json(ROOT / config["entity_dictionary"])
    relations = build_canon_relations.load_or_build(config)

    candidates: list[dict[str, Any]] = []
    check_registry_paths(candidates, registry, limit)
    check_excluded_index_entries(candidates, config, index)
    check_registry_status_mismatch(candidates, registry)
    check_alias_collisions(candidates, entities)
    check_temporary_markers(candidates)
    check_chapter_status_mismatch(candidates)
    check_relation_status_edges(candidates, relations)

    severity_order = {"high": 0, "medium": 1, "low": 2}
    candidates.sort(key=lambda item: (severity_order.get(item["severity"], 9), item["kind"], item["title"]))
    return {
        "schema_version": "0.1",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "truth_boundary": "Temporary continuity/conflict candidates. This report does not decide canon and must not enter the knowledge base or retrieval truth set.",
        "stats": {"candidates": len(candidates)},
        "candidates": candidates,
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Continuity Candidate Report",
        "",
        f"- Generated: {report['generated_at']}",
        f"- Candidate count: {report['stats']['candidates']}",
        "- Boundary: temporary report; inspect before changing canon.",
        "",
    ]
    if not report["candidates"]:
        lines.append("No candidates found.")
        return "\n".join(lines) + "\n"
    for index, candidate in enumerate(report["candidates"], start=1):
        lines.append(f"## {index}. [{candidate['severity']}] {candidate['title']}")
        lines.append("")
        lines.append(f"- Type: `{candidate['kind']}`")
        lines.append(f"- Why look: {candidate['why']}")
        lines.append(f"- Suggested check: {candidate['suggestion']}")
        lines.append("- Evidence:")
        for item in candidate["evidence"]:
            lines.append(f"  - {item}")
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Find lightweight continuity/conflict candidates.")
    tool_utils.add_common_report_args(
        parser,
        markdown_default=str(DEFAULT_REPORT),
        json_default="novel_assistant/reports/continuity_candidates/last_continuity_candidates.json",
    )
    parser.add_argument("--json", action="store_true", help="Print JSON to stdout instead of Markdown.")
    parser.add_argument("--limit", type=int, default=24, help="Evidence limit per candidate type.")
    args = parser.parse_args()

    if args.force_rebuild:
        import rebuild_all

        rebuild_all.main()

    report = build_candidates(args.limit)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        if not args.no_write:
            tool_utils.write_json_if_allowed(tool_utils.resolve_output_path(args.json_output), report)
        return

    markdown = render_markdown(report)
    output = tool_utils.resolve_output_path(args.output, DEFAULT_REPORT)
    if args.no_write:
        print(markdown)
    else:
        tool_utils.write_text_if_allowed(output, markdown)
        tool_utils.write_json_if_allowed(tool_utils.resolve_output_path(args.json_output), report)
        print(f"continuity candidates: {report['stats']['candidates']} -> {output}")


if __name__ == "__main__":
    main()
