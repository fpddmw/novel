from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
from typing import Any

import context_pack
import tool_utils


ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / "novel_assistant/reports/impact_analysis/last_impact_analysis.md"


def classify(path: str) -> str:
    if path.startswith("第一卷/正文/"):
        return "manuscript"
    if path.startswith("第一卷/"):
        return "outline_or_plan"
    if "knowledge_base/characters" in path:
        return "character_card"
    if "knowledge_base/info_debts" in path or "knowledge_base/foreshadowing" in path:
        return "foreshadowing_or_info_debt"
    if "knowledge_base/knowledge_boundaries" in path:
        return "knowledge_boundary"
    if "knowledge_base/timeline_positions" in path or "knowledge_base/timelines" in path:
        return "timeline_or_position"
    if "knowledge_base/voice_library" in path:
        return "voice_library"
    if "knowledge_base/factions" in path:
        return "faction_card"
    if "knowledge_base/glossary" in path:
        return "glossary"
    if path.startswith("设定相关/"):
        return "setting_source"
    return "other"


def render(change: str, chunks: list[dict[str, Any]], hits: list[dict[str, Any]], keywords: list[str]) -> str:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for chunk in chunks:
        grouped.setdefault(classify(chunk.get("path", "")), []).append(chunk)

    lines: list[str] = []
    lines.append("# Change Impact Analysis")
    lines.append("")
    lines.append(f"- Generated: {datetime.now().isoformat(timespec='seconds')}")
    lines.append(f"- Change/query: {change}")
    lines.append("")
    lines.append("This report lists likely affected materials. It does not decide whether the change is good or mandatory.")
    lines.append("")
    lines.append("## Entity Hits")
    if hits:
        for hit in hits:
            lines.append(f"- {hit.get('group')}: {hit.get('name')} (matched {hit.get('matched_alias')})")
    else:
        lines.append("- No entity hits. Consider adding aliases to `novel_assistant/knowledge_base/entities.json`.")
    lines.append("")
    lines.append("## Keywords")
    lines.append("、".join(keywords) if keywords else "n/a")
    lines.append("")
    lines.append("## Likely Affected Areas")
    priority = [
        "manuscript",
        "outline_or_plan",
        "character_card",
        "foreshadowing_or_info_debt",
        "knowledge_boundary",
        "timeline_or_position",
        "voice_library",
        "faction_card",
        "glossary",
        "setting_source",
        "other"
    ]
    for group in priority:
        items = grouped.get(group, [])
        if not items:
            continue
        lines.append(f"### {group}")
        seen: set[str] = set()
        for item in items:
            path = item.get("path", "")
            if path in seen:
                continue
            seen.add(path)
            lines.append(f"- `{path}`")
        lines.append("")
    lines.append("## Evidence Snippets")
    for item in chunks[:16]:
        text = item.get("text", "").strip().replace("\n", " ")
        if len(text) > 260:
            text = text[:260] + "..."
        lines.append(f"- `{item.get('path')}` ({item.get('title')}, score {item.get('score')}): {text}")
    lines.append("")
    lines.append("## Agent Reading Note")
    lines.append("")
    lines.append(
        "Use this report as a map of likely touched materials. The agent still needs to judge "
        "whether the proposed change alters knowledge, motive, relationship pressure, information debt, "
        "timeline position, chapter plan, or source traceability, and whether those effects are desirable."
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Find likely affected materials for a proposed setting or relationship change.")
    parser.add_argument("change", help="Proposed change or concern")
    parser.add_argument("--top-k", type=int, default=24, help="Number of evidence chunks to inspect")
    parser.add_argument("--output", default=str(OUTPUT), help="Output markdown path")
    parser.add_argument("--markdown", dest="output", default=str(OUTPUT), help="Alias for --output.")
    parser.add_argument("--json-output", default=None, help="Optional JSON metadata output path.")
    parser.add_argument("--no-write", action="store_true", help="Print the Markdown report instead of writing output files.")
    parser.add_argument("--force-rebuild", action="store_true", help="Rebuild derived caches before analysis.")
    args = parser.parse_args()
    if args.force_rebuild:
        import rebuild_all

        rebuild_all.main()
    config = context_pack.load_json(context_pack.CONFIG_PATH)
    index = context_pack.ensure_index(config)
    chunks, hits, keywords = context_pack.top_chunks(index, args.change, "sync", args.top_k)
    markdown = render(args.change, chunks, hits, keywords)
    output = tool_utils.resolve_output_path(args.output, OUTPUT)
    metadata = {
        "schema_version": "0.1",
        "change": args.change,
        "markdown_output": tool_utils.display_path(output),
        "chunks": len(chunks),
        "keywords": keywords,
    }
    if args.no_write:
        print(markdown)
    else:
        tool_utils.write_text_if_allowed(output, markdown)
        tool_utils.write_json_if_allowed(tool_utils.resolve_output_path(args.json_output), metadata)
        print(f"impact analysis -> {output}")


if __name__ == "__main__":
    main()
