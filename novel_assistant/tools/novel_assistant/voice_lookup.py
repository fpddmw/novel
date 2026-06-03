from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
VOICE_LIBRARY = ROOT / "novel_assistant/knowledge_base/voice_library/characters.json"
OUTPUT = ROOT / "novel_assistant/reports/voice_library/last_voice_profile.md"


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def matches(character: dict[str, Any], query: str | None) -> bool:
    if not query:
        return True
    query_l = query.lower()
    values = [character.get("id", ""), character.get("name", "")]
    return any(query_l in str(value).lower() or str(value).lower() in query_l for value in values)


def render(characters: list[dict[str, Any]], query: str | None) -> str:
    lines: list[str] = []
    lines.append("# Voice Library Report")
    lines.append("")
    lines.append(f"- Generated: {datetime.now().isoformat(timespec='seconds')}")
    if query:
        lines.append(f"- Query: {query}")
    lines.append("")
    for character in characters:
        lines.append(f"## {character.get('name')} (`{character.get('id')}`)")
        lines.append("")
        lines.append(f"- Voice: {character.get('voice_summary')}")
        source_refs = character.get("source_refs", [])
        if source_refs:
            lines.append("- Sources: " + "、".join(f"`{item}`" for item in source_refs))
        for key, label in [
            ("typical_reactions", "Typical reactions"),
            ("sample_cues", "Useful cues"),
            ("avoid", "Avoid"),
        ]:
            values = character.get(key, [])
            if values:
                lines.append(f"- {label}:")
                for value in values:
                    lines.append(f"  - {value}")
        notes = character.get("interaction_notes", [])
        if notes:
            lines.append("- Interaction notes:")
            for note in notes:
                lines.append(f"  - With {note.get('with')}: {note.get('pattern')}")
        lines.append("")
    if not characters:
        lines.append("No matching character profile.")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Look up character voice profiles.")
    parser.add_argument("character", nargs="?", help="Character name or id")
    parser.add_argument("--output", default=None, help="Output markdown path")
    args = parser.parse_args()
    data = load_json(VOICE_LIBRARY)
    selected = [char for char in data.get("characters", []) if matches(char, args.character)]
    markdown = render(selected, args.character)
    output = Path(args.output) if args.output else OUTPUT
    if not output.is_absolute():
        output = ROOT / output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(markdown, encoding="utf-8-sig")
    print(f"voice profile -> {output}")


if __name__ == "__main__":
    main()
