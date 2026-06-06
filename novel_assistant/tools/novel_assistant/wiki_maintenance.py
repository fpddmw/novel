from __future__ import annotations

import argparse
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

import tool_utils

ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = Path(__file__).with_name("config.json")


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def normalize_path(value: str) -> str:
    return value.replace("\\", "/").strip("/")


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def output_path(config: dict[str, Any]) -> Path:
    return ROOT / normalize_path(config.get("wiki_maintenance_output", "novel_assistant/reports/wiki_maintenance/last_report.md"))


def load_wiki(config: dict[str, Any]) -> dict[str, Any]:
    import build_wiki_index

    return build_wiki_index.load_or_build(config)


def entity_records(config: dict[str, Any]) -> list[dict[str, Any]]:
    data = load_json(ROOT / config["entity_dictionary"])
    records: list[dict[str, Any]] = []
    for group in ("characters", "factions", "locations", "terms"):
        for item in data.get(group, []):
            records.append(
                {
                    "group": group,
                    "id": item.get("id", ""),
                    "name": item.get("name", ""),
                    "aliases": item.get("aliases", []),
                }
            )
    return records


def graph_nodes(config: dict[str, Any]) -> list[dict[str, Any]]:
    path = ROOT / config.get("story_graph_nodes_output", "novel_assistant/retrieval/index/story_graph_nodes.jsonl")
    import build_story_graph

    build_story_graph.load_or_build(config)
    return load_jsonl(path)


def alias_collisions(pages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    aliases: dict[str, list[dict[str, str]]] = defaultdict(list)
    for page in pages:
        names = [page.get("title", ""), page.get("id", "")]
        names.extend(page.get("aliases", []))
        for name in [str(name).strip() for name in names if str(name).strip()]:
            aliases[name].append({"id": page.get("id", ""), "title": page.get("title", ""), "path": page.get("path", "")})
    return [
        {"alias": alias, "pages": values}
        for alias, values in sorted(aliases.items())
        if len({item["id"] for item in values}) > 1
    ]


def orphan_pages(pages: list[dict[str, Any]], links: list[dict[str, Any]]) -> list[dict[str, Any]]:
    incoming = {link.get("target_id") for link in links if link.get("target_id")}
    outgoing = {link.get("source_id") for link in links if link.get("target_exists")}
    orphans: list[dict[str, Any]] = []
    for page in pages:
        if page.get("kind") in {"guide", "author_preference", "agent_memory"}:
            continue
        if page.get("id") not in incoming and page.get("id") not in outgoing:
            orphans.append(page)
    return orphans


def json_wiki_drift(config: dict[str, Any], pages: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    page_ids = {page.get("id") for page in pages}
    entities = entity_records(config)
    missing_wiki = [record for record in entities if record.get("id") and record["id"] not in page_ids]
    entity_ids = {record.get("id") for record in entities}
    wiki_without_entity = [
        page
        for page in pages
        if page.get("kind") in {"character", "location", "faction", "term"}
        and page.get("id") not in entity_ids
    ]
    return {"entities_without_wiki": missing_wiki, "wiki_without_entity_record": wiki_without_entity}


def manuscript_candidates(config: dict[str, Any]) -> list[dict[str, Any]]:
    path = ROOT / normalize_path(
        config.get("manuscript_relation_candidates_output", "novel_assistant/retrieval/index/manuscript_relation_candidates.jsonl")
    )
    import build_story_graph

    build_story_graph.load_or_build(config)
    candidates = [
        item
        for item in load_jsonl(path)
        if item.get("record_type") != "edge" or item.get("predicate") != "source_mentions"
    ]
    return sorted(
        candidates,
        key=lambda item: (
            item.get("source_path", ""),
            item.get("source_field", ""),
            item.get("record_type", ""),
            item.get("name", item.get("subject_name", "")),
            item.get("predicate", ""),
            item.get("object_name", ""),
        ),
    )


def render_manuscript_candidate(item: dict[str, Any]) -> str:
    source = f"source=`{item.get('source_path')}` field=`{item.get('source_field')}`"
    if item.get("record_type") == "edge":
        return (
            f"- {item.get('subject_name')} --{item.get('predicate')}--> {item.get('object_name')} "
            f"`{item.get('id')}` [edge; {item.get('canon_status')}; authority={item.get('source_authority')}] {source}"
        )
    return (
        f"- {item.get('name')} `{item.get('id')}` [{item.get('type')}; "
        f"{item.get('canon_status')}; authority={item.get('source_authority')}] {source}"
    )


def scope_status_audit(pages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    warnings: list[dict[str, Any]] = []
    for page in pages:
        kind = page.get("kind", "")
        status = page.get("status", "")
        scope = page.get("scope", "")
        if status == "stable" and scope in {"project", "worldbuilding"} and kind in {"plot_thread", "thread", "event"}:
            warnings.append({"page": page, "reason": "plot thread/event marked stable at broad scope may over-constrain retrieval"})
        if kind in {"author_preference", "agent_memory"} and scope != "methodology":
            warnings.append({"page": page, "reason": "method memory should use methodology scope"})
        if kind not in {"guide", "author_preference", "agent_memory"} and status in {"observing", "temporary"}:
            warnings.append({"page": page, "reason": "story-world page has low-authority status; ensure it should be indexed"})
        if not page.get("summary"):
            warnings.append({"page": page, "reason": "page summary is empty"})
    return warnings


def render_report(result: dict[str, Any]) -> str:
    lines = [
        "# Wiki Maintenance Report",
        "",
        f"- generated_at: {result['generated_at']}",
        "- boundary: maintenance reports are diagnostics under reports/, not canon and not retrieval truth.",
        "",
        "## Summary",
        "",
    ]
    for key, value in result["stats"].items():
        lines.append(f"- {key}: {value}")
    lines.append("")

    sections = [
        ("Broken Links", result["broken_links"], lambda item: f"- `{item.get('source_id')}` -> `{item.get('target')}` in `{item.get('source_path')}`"),
        ("Orphan Pages", result["orphan_pages"], lambda item: f"- `{item.get('id')}` {item.get('title')} ({item.get('kind')}/{item.get('status')}) `{item.get('path')}`"),
        ("Alias Collisions", result["alias_collisions"], lambda item: f"- `{item.get('alias')}`: " + "、".join(f"{p['title']} `{p['id']}`" for p in item.get("pages", []))),
        ("Entities Without Wiki", result["json_wiki_drift"]["entities_without_wiki"], lambda item: f"- {item.get('name')} `{item.get('id')}` [{item.get('group')}]"),
        ("Wiki Without Entity Record", result["json_wiki_drift"]["wiki_without_entity_record"], lambda item: f"- {item.get('title')} `{item.get('id')}` [{item.get('kind')}] `{item.get('path')}`"),
        ("Manuscript Candidates Needing Review", result["manuscript_candidates"], render_manuscript_candidate),
        ("Scope/Status Warnings", result["scope_status_warnings"], lambda item: f"- {item['reason']}: {item['page'].get('title')} `{item['page'].get('id')}`"),
    ]
    for title, values, formatter in sections:
        lines.extend([f"## {title}", ""])
        if not values:
            lines.append("- none")
        else:
            for value in values[:80]:
                lines.append(formatter(value))
            if len(values) > 80:
                lines.append(f"- ... {len(values) - 80} more")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def build_report() -> dict[str, Any]:
    config = load_json(CONFIG_PATH)
    wiki = load_wiki(config)
    pages = wiki.get("pages", [])
    links = wiki.get("links", [])
    broken = [link for link in links if not link.get("target_exists")]
    result = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "pages": pages,
        "links": links,
        "broken_links": broken,
        "orphan_pages": orphan_pages(pages, links),
        "alias_collisions": alias_collisions(pages),
        "json_wiki_drift": json_wiki_drift(config, pages),
        "manuscript_candidates": manuscript_candidates(config),
        "scope_status_warnings": scope_status_audit(pages),
    }
    result["stats"] = {
        "pages": len(pages),
        "links": len(links),
        "broken_links": len(result["broken_links"]),
        "orphan_pages": len(result["orphan_pages"]),
        "alias_collisions": len(result["alias_collisions"]),
        "entities_without_wiki": len(result["json_wiki_drift"]["entities_without_wiki"]),
        "wiki_without_entity_record": len(result["json_wiki_drift"]["wiki_without_entity_record"]),
        "manuscript_candidates": len(result["manuscript_candidates"]),
        "scope_status_warnings": len(result["scope_status_warnings"]),
    }
    return result


def command_report(args: argparse.Namespace) -> int:
    config = load_json(CONFIG_PATH)
    if args.force_rebuild:
        import rebuild_all

        rebuild_all.main()
    result = build_report()
    printable = {k: v for k, v in result.items() if k not in {"pages", "links"}}
    if args.json_output and not args.no_write:
        tool_utils.write_json_if_allowed(tool_utils.resolve_output_path(args.json_output), printable)
    if args.json:
        print(json.dumps(printable, ensure_ascii=False, indent=2))
        return 0
    markdown = render_report(result)
    output = tool_utils.resolve_output_path(args.output, output_path(config))
    if args.no_write:
        print(markdown)
    else:
        tool_utils.write_text_if_allowed(output, markdown)
        print(f"wiki maintenance report -> {output}")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Wiki maintenance diagnostics.")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--output", default="")
    parser.add_argument("--markdown", dest="output", default="")
    parser.add_argument("--json-output", default=None)
    parser.add_argument("--no-write", action="store_true")
    parser.add_argument("--force-rebuild", action="store_true")
    args = parser.parse_args()
    raise SystemExit(command_report(args))


if __name__ == "__main__":
    main()
