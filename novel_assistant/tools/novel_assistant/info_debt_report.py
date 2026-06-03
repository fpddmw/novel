from __future__ import annotations

import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
INFO_DEBTS = ROOT / "novel_assistant/knowledge_base/info_debts/volume_01.json"
BOUNDARIES = ROOT / "novel_assistant/knowledge_base/knowledge_boundaries/volume_01.json"
POSITIONS = ROOT / "novel_assistant/knowledge_base/timeline_positions/volume_01.json"
OUTPUT = ROOT / "novel_assistant/reports/info_debts/volume_01_report.md"


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_report() -> Path:
    debts = load_json(INFO_DEBTS)
    boundaries = load_json(BOUNDARIES)
    positions = load_json(POSITIONS)
    items = debts.get("items", [])
    status_counts = Counter(item.get("status", "unknown") for item in items)
    by_chapter: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in items:
        chapter = str(item.get("expected_payoff", {}).get("chapter", "unknown"))
        by_chapter[chapter].append(item)

    lines: list[str] = []
    lines.append("# Volume 01 Info Debt Report")
    lines.append("")
    lines.append(f"- Generated: {datetime.now().isoformat(timespec='seconds')}")
    lines.append(f"- Items: {len(items)}")
    lines.append("")
    lines.append("## Status Summary")
    lines.append("")
    lines.append("| Status | Count |")
    lines.append("|---|---:|")
    for status, count in sorted(status_counts.items()):
        lines.append(f"| {status} | {count} |")
    lines.append("")
    lines.append("## Open Debts")
    lines.append("")
    for item in items:
        if item.get("status") == "paid":
            continue
        payoff = item.get("expected_payoff", {})
        planted = item.get("planted_at", {})
        lines.append(f"### {item.get('name')} (`{item.get('id')}`)")
        lines.append(f"- Status: `{item.get('status')}`")
        lines.append(f"- Planted: Chapter {planted.get('chapter')} {planted.get('title')} / `{planted.get('path')}`")
        lines.append(f"- Reader knows: {item.get('reader_knows')}")
        lines.append(f"- Expected payoff: Chapter {payoff.get('chapter')} {payoff.get('title')} - {payoff.get('mode')}")
        lines.append(f"- Risk: {item.get('risk')}")
        who_knows = item.get("who_knows", [])
        if who_knows:
            lines.append("- Knowledge boundary:")
            for entry in who_knows:
                lines.append(
                    f"  - {entry.get('character')}: knows {entry.get('knows')}; "
                    f"does not know {entry.get('does_not_know')}"
                )
        lines.append("")
    lines.append("## Payoff Map")
    lines.append("")
    for chapter, chapter_items in sorted(by_chapter.items(), key=lambda p: p[0]):
        names = "、".join(item.get("name", "") for item in chapter_items)
        lines.append(f"- Chapter {chapter}: {names}")
    lines.append("")
    lines.append("## Character Knowledge Boundary Index")
    lines.append("")
    for chapter in boundaries.get("chapters", []):
        lines.append(f"### Chapter {chapter.get('chapter')}: {chapter.get('title')}")
        for entry in chapter.get("boundary", []):
            knows = "；".join(entry.get("knows", []))
            unknown = "；".join(entry.get("does_not_know", []))
            mistaken = "；".join(entry.get("misbelieves_or_underestimates", []))
            lines.append(f"- {entry.get('character')}")
            lines.append(f"  - Knows: {knows or 'n/a'}")
            lines.append(f"  - Does not know: {unknown or 'n/a'}")
            if mistaken:
                lines.append(f"  - Misbelieves/underestimates: {mistaken}")
        lines.append("")
    lines.append("## Character Position Index")
    lines.append("")
    for chapter in positions.get("chapters", []):
        locations = "、".join(chapter.get("locations", []))
        lines.append(f"### Chapter {chapter.get('chapter')}: {chapter.get('title')}")
        lines.append(f"- Locations: {locations}")
        for entry in chapter.get("positions", []):
            meets = "、".join(entry.get("meets_or_interacts", []))
            changes = "；".join(entry.get("relation_changes", []))
            lines.append(f"- {entry.get('character')}: {entry.get('where')}")
            if meets:
                lines.append(f"  - Meets/interacts: {meets}")
            if changes:
                lines.append(f"  - Relation changes: {changes}")
        lines.append("")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")
    return OUTPUT


if __name__ == "__main__":
    print(f"info debt report -> {write_report()}")
