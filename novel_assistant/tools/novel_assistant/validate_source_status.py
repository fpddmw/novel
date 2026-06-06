from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

import build_canon_relations
import build_story_graph
import tool_utils


ROOT = tool_utils.ROOT
CONFIG_PATH = tool_utils.CONFIG_PATH
DEFAULT_MARKDOWN = "novel_assistant/reports/validation/source_status.md"
DEFAULT_JSON = "novel_assistant/reports/validation/source_status.json"
ALLOWED_INDEX_POLICIES = {"trusted_source", "derived_cache", "excluded", "reference_only"}


def load_json(path: Path) -> Any:
    return tool_utils.load_json(path)


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def registry_items(config: dict[str, Any]) -> list[dict[str, Any]]:
    path = ROOT / config.get("source_registry", "novel_assistant/knowledge_base/sources.json")
    data = load_json(path)
    items: list[dict[str, Any]] = []
    for section in ("canonical_sources", "knowledge_cards"):
        for index, item in enumerate(data.get(section, [])):
            if isinstance(item, dict):
                copy = dict(item)
                copy["_section"] = section
                copy["_index"] = index
                items.append(copy)
    return items


def policy_values(config: dict[str, Any]) -> tuple[set[str], set[str]]:
    policy = load_json(ROOT / config.get("canon_policy", "novel_assistant/knowledge_base/canon_layers.json"))
    statuses = {item.get("id") for item in policy.get("canon_statuses", []) if isinstance(item, dict)}
    layers = {item.get("id") for item in policy.get("canon_layers", []) if isinstance(item, dict)}
    return {str(item) for item in statuses if item}, {str(item) for item in layers if item}


def add_issue(
    issues: list[dict[str, Any]],
    *,
    severity: str,
    kind: str,
    message: str,
    path: str = "",
    evidence: str = "",
) -> None:
    issues.append(
        {
            "severity": severity,
            "kind": kind,
            "message": message,
            "path": path,
            "evidence": evidence,
        }
    )


def source_is_planning(source_meta: dict[str, Any] | None) -> bool:
    return tool_utils.source_is_planning_material(source_meta)


def validate_registry(config: dict[str, Any], issues: list[dict[str, Any]]) -> dict[str, int]:
    valid_statuses, valid_layers = policy_values(config)
    stats = {"registry_items": 0, "planning_sources": 0}
    for item in registry_items(config):
        stats["registry_items"] += 1
        path = tool_utils.normalize_path(str(item.get("path", "")))
        status = str(item.get("canon_status", ""))
        layer = str(item.get("canon_layer", ""))
        source_type = str(item.get("type", ""))
        policy = item.get("record_status_policy")
        if not path:
            add_issue(issues, severity="high", kind="missing_source_path", message="Source registry item has no path.")
            continue
        if not (ROOT / path).exists() and item.get("index_policy") != "derived_cache":
            add_issue(
                issues,
                severity="medium",
                kind="missing_source_file",
                message="Source registry path does not resolve.",
                path=path,
            )
        if status not in valid_statuses:
            add_issue(
                issues,
                severity="medium",
                kind="unknown_source_status",
                message=f"Unknown canon_status {status!r}.",
                path=path,
            )
        if layer not in valid_layers:
            add_issue(
                issues,
                severity="medium",
                kind="unknown_source_layer",
                message=f"Unknown canon_layer {layer!r}.",
                path=path,
            )
        if item.get("index_policy") not in ALLOWED_INDEX_POLICIES:
            add_issue(
                issues,
                severity="low",
                kind="unknown_index_policy",
                message=f"Unknown index_policy {item.get('index_policy')!r}.",
                path=path,
            )
        if policy and policy not in tool_utils.SOURCE_STATUS_OVERRIDE_POLICIES:
            add_issue(
                issues,
                severity="medium",
                kind="unknown_record_status_policy",
                message=f"Unknown record_status_policy {policy!r}.",
                path=path,
            )
        source_meta = {"canon_status": status, "canon_layer": layer, "type": source_type}
        if source_is_planning(source_meta):
            stats["planning_sources"] += 1
        if source_is_planning(source_meta) and status in tool_utils.STRONG_STATUSES:
            add_issue(
                issues,
                severity="high",
                kind="planning_source_has_strong_status",
                message="Planning source is registered with a strong canon_status.",
                path=path,
                evidence=f"type={source_type} status={status} layer={layer}",
            )
    return stats


def validate_records(records: list[dict[str, Any]], issues: list[dict[str, Any]], *, label: str) -> dict[str, int]:
    stats = {"records": len(records), "records_from_planning": 0, "adjusted_records": 0}
    for record in records:
        status = record.get("canon_status", "")
        source_meta = record.get("source_metadata")
        source_path = record.get("source_path", "")
        source_field = record.get("source_field", "")
        if source_is_planning(source_meta):
            stats["records_from_planning"] += 1
            if status in tool_utils.STRONG_STATUSES:
                add_issue(
                    issues,
                    severity="high",
                    kind=f"{label}_planning_record_strong_status",
                    message="Planning source produced a strong derived record.",
                    path=source_path,
                    evidence=f"{source_field} status={status}",
                )
        adjustment = record.get("source_status_adjustment")
        if adjustment:
            stats["adjusted_records"] += 1
            if not adjustment.get("to_status") or not adjustment.get("to_layer"):
                add_issue(
                    issues,
                    severity="medium",
                    kind=f"{label}_adjustment_missing_target",
                    message="Source status adjustment should record both original and capped status/layer.",
                    path=source_path,
                    evidence=source_field,
                )
    return stats


def validate_chapter_plan_fields(config: dict[str, Any], issues: list[dict[str, Any]]) -> dict[str, int]:
    path = ROOT / "novel_assistant/knowledge_base/chapter_plans/volume_01.json"
    if not path.exists():
        return {"checked": 0}
    chapters = load_json(path).get("chapters", [])
    built = build_canon_relations.load_or_build(config)
    checked = 0
    for item in built.get("assertions", []):
        if item.get("source_path") != "novel_assistant/knowledge_base/chapter_plans/volume_01.json":
            continue
        match = re.match(r"chapters\[(\d+)\]", str(item.get("source_field", "")))
        if not match:
            continue
        checked += 1
        index = int(match.group(1))
        scope_chapter = item.get("scope", {}).get("chapter")
        if index >= len(chapters):
            add_issue(
                issues,
                severity="high",
                kind="chapter_plan_source_field_out_of_range",
                message="Chapter plan source_field array index is out of range.",
                path=item.get("source_path", ""),
                evidence=item.get("source_field", ""),
            )
            continue
        if chapters[index].get("number") != scope_chapter:
            add_issue(
                issues,
                severity="high",
                kind="chapter_plan_source_field_not_array_index",
                message="Chapter plan source_field does not point to the JSON array index for its scoped chapter.",
                path=item.get("source_path", ""),
                evidence=f"{item.get('source_field')} scope.chapter={scope_chapter} actual.number={chapters[index].get('number')}",
            )
    return {"checked": checked}


def validate(*, force_rebuild: bool = False) -> dict[str, Any]:
    config = load_json(CONFIG_PATH)
    if force_rebuild:
        build_canon_relations.build()
        build_story_graph.build()

    issues: list[dict[str, Any]] = []
    registry_stats = validate_registry(config, issues)
    relations = build_canon_relations.load_or_build(config).get("assertions", [])
    nodes = load_jsonl(ROOT / config.get("story_graph_nodes_output", "novel_assistant/retrieval/index/story_graph_nodes.jsonl"))
    edges = load_jsonl(ROOT / config.get("story_graph_edges_output", "novel_assistant/retrieval/index/story_graph_edges.jsonl"))
    relation_stats = validate_records(relations, issues, label="canon_relation")
    node_stats = validate_records(nodes, issues, label="story_graph_node")
    edge_stats = validate_records(edges, issues, label="story_graph_edge")
    chapter_stats = validate_chapter_plan_fields(config, issues)

    severity_order = {"high": 0, "medium": 1, "low": 2}
    issues.sort(key=lambda item: (severity_order.get(item["severity"], 9), item["kind"], item.get("path", "")))
    return {
        "schema_version": "0.1",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "mechanism_version": tool_utils.MECHANISM_VERSION,
        "ok": not any(item["severity"] in {"high", "medium"} for item in issues),
        "issues": issues,
        "stats": {
            "registry": registry_stats,
            "canon_relations": relation_stats,
            "story_graph_nodes": node_stats,
            "story_graph_edges": edge_stats,
            "chapter_plan_fields": chapter_stats,
        },
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Source Status Validation",
        "",
        f"- Generated: {report['generated_at']}",
        f"- Mechanism version: `{report['mechanism_version']}`",
        f"- OK: {report['ok']}",
        "",
    ]
    if not report["issues"]:
        lines.append("No source-status governance issues found.")
    else:
        for issue in report["issues"]:
            lines.append(f"- [{issue['severity']}] `{issue['kind']}` {issue['message']}")
            if issue.get("path"):
                lines.append(f"  Path: `{issue['path']}`")
            if issue.get("evidence"):
                lines.append(f"  Evidence: {issue['evidence']}")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate source status governance across registry and derived relation outputs.")
    tool_utils.add_common_report_args(
        parser,
        markdown_default=DEFAULT_MARKDOWN,
        json_default=DEFAULT_JSON,
        include_force_rebuild=True,
    )
    parser.add_argument("--json", action="store_true", help="Print JSON to stdout.")
    args = parser.parse_args()

    report = validate(force_rebuild=args.force_rebuild)
    markdown = render_markdown(report)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    elif args.no_write:
        print(markdown)
    else:
        print(f"source status validation -> {tool_utils.resolve_output_path(args.output, DEFAULT_MARKDOWN)}")

    tool_utils.write_text_if_allowed(tool_utils.resolve_output_path(args.output, DEFAULT_MARKDOWN), markdown, no_write=args.no_write)
    tool_utils.write_json_if_allowed(tool_utils.resolve_output_path(args.json_output, DEFAULT_JSON), report, no_write=args.no_write)
    raise SystemExit(0 if report["ok"] else 1)


if __name__ == "__main__":
    main()
