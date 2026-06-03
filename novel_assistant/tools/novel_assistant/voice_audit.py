from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = Path(__file__).with_name("config.json")
VOICE_LIBRARY = ROOT / "novel_assistant/knowledge_base/voice_library/characters.json"
DEFAULT_MARKDOWN = "novel_assistant/reports/voice_library/last_voice_audit.md"
DEFAULT_JSON = "novel_assistant/reports/voice_library/last_voice_audit.json"


DIALOGUE_RE = re.compile(r"[\"“]([^\"”]+)[\"”]")

RISK_PATTERNS = [
    {
        "category": "outline_language_in_dialogue",
        "severity": "P1",
        "pattern": re.compile(r"(这意味着|基于|目前的处境|我不知道这意味着|换句话说|所以你最好|如果不想)"),
        "message": "Dialogue may be explaining the plan or situation instead of acting within the exchange.",
    },
    {
        "category": "template_banter",
        "severity": "P2",
        "pattern": re.compile(r"(你说过|我什么时候|那是事实|你不觉得|不觉得这有什么|我很乐意)"),
        "message": "Dialogue may be using reusable banter/legalistic phrasing rather than character-specific leverage.",
    },
    {
        "category": "emotion_label",
        "severity": "P2",
        "pattern": re.compile(r"(愤怒|悲伤|害怕|恐惧|警觉|第一反应不是|第一反应)"),
        "message": "Emotion may be labelled before it becomes behavior, silence, or practical action.",
    },
    {
        "category": "excessive_certainty",
        "severity": "P2",
        "pattern": re.compile(r"(完全明白|精准|似乎没有任何问题|显然不是|任何人都能听出来)"),
        "message": "Narration may be over-certifying interpretation instead of letting the exchange carry it.",
    },
]


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def normalize_path(value: str) -> str:
    return value.replace("\\", "/").strip()


def resolve_output(value: str) -> Path:
    path = Path(normalize_path(value))
    if not path.is_absolute():
        path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def configured_default(key: str, fallback: str) -> str:
    if not CONFIG_PATH.exists():
        return fallback
    config = load_json(CONFIG_PATH)
    return str(config.get(key, fallback))


def resolve_target(value: str) -> Path:
    path = Path(normalize_path(value))
    if not path.is_absolute():
        path = ROOT / path
    return path


def find_character_profiles(query: str | None) -> list[dict[str, Any]]:
    if not VOICE_LIBRARY.exists():
        return []
    data = load_json(VOICE_LIBRARY)
    if not query:
        return []
    query_l = query.lower()
    selected = []
    for character in data.get("characters", []):
        values = [character.get("id", ""), character.get("name", "")]
        if any(query_l in str(value).lower() or str(value).lower() in query_l for value in values):
            selected.append(character)
    return selected


def speaker_hint(line: str) -> str:
    before_quote = re.split(r"[\"“]", line, maxsplit=1)[0]
    after_quote = re.split(r"[\"”]", line, maxsplit=1)[-1]
    for text in (before_quote, after_quote):
        hit = re.search(r"(莱恩|维克多|艾琳娜|西尔维娅|托比|贝内迪托|斯特凡|马尔科|布莱克)", text)
        if hit:
            return hit.group(1)
    return ""


def risk_for_dialogue(line_no: int, line: str, speech: str, speaker: str, max_dialogue_chars: int) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    if len(speech) > max_dialogue_chars:
        findings.append(
            {
                "severity": "P1",
                "line": line_no,
                "category": "long_dialogue_turn",
                "speaker_hint": speaker,
                "message": "Dialogue turn is long enough to risk becoming exposition rather than situated speech.",
                "snippet": speech,
            }
        )
    for item in RISK_PATTERNS:
        if item["pattern"].search(speech):
            findings.append(
                {
                    "severity": item["severity"],
                    "line": line_no,
                    "category": item["category"],
                    "speaker_hint": speaker,
                    "message": item["message"],
                    "snippet": speech,
                }
            )
    return findings


def risk_for_narration(line_no: int, line: str) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    for item in RISK_PATTERNS:
        if item["pattern"].search(line):
            findings.append(
                {
                    "severity": item["severity"],
                    "line": line_no,
                    "category": "narration_" + item["category"],
                    "speaker_hint": "",
                    "message": item["message"],
                    "snippet": line.strip(),
                }
            )
    return findings


def audit_text(text: str, max_dialogue_chars: int) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        dialogues = DIALOGUE_RE.findall(line)
        if dialogues:
            speaker = speaker_hint(line)
            for speech in dialogues:
                findings.extend(risk_for_dialogue(line_no, line, speech, speaker, max_dialogue_chars))
        else:
            findings.extend(risk_for_narration(line_no, line))
    return findings


def render_markdown(
    *,
    target: str,
    findings: list[dict[str, Any]],
    profiles: list[dict[str, Any]],
    max_dialogue_chars: int,
) -> str:
    lines: list[str] = []
    lines.append("# Character Voice Audit")
    lines.append("")
    lines.append(f"- Generated: {datetime.now().isoformat(timespec='seconds')}")
    lines.append(f"- Target: `{target}`")
    lines.append(f"- Dialogue length threshold: {max_dialogue_chars} characters")
    lines.append("- Boundary: temporary surface evidence for character voice review; not canon and not a replacement for scene judgement.")
    lines.append("")
    if profiles:
        lines.append("## Voice Profile Context")
        lines.append("")
        for profile in profiles:
            lines.append(f"### {profile.get('name')} (`{profile.get('id')}`)")
            lines.append("")
            lines.append(f"- Voice: {profile.get('voice_summary', '')}")
            avoid = profile.get("avoid", [])
            if avoid:
                lines.append("- Avoid:")
                for item in avoid:
                    lines.append(f"  - {item}")
            notes = profile.get("interaction_notes", [])
            if notes:
                lines.append("- Interaction notes:")
                for note in notes:
                    lines.append(f"  - With {note.get('with')}: {note.get('pattern')}")
            lines.append("")
    lines.append("## Findings")
    lines.append("")
    if not findings:
        lines.append("No surface voice risks found. This does not prove the dialogue works; it only means the scanner did not catch common signals.")
    else:
        lines.append("| Severity | Line | Speaker | Category | Message | Snippet |")
        lines.append("|---|---:|---|---|---|---|")
        for item in findings:
            snippet = str(item.get("snippet", "")).replace("|", "｜").replace("\n", " ")
            if len(snippet) > 120:
                snippet = snippet[:117] + "..."
            lines.append(
                f"| {item.get('severity')} | {item.get('line')} | {item.get('speaker_hint') or '-'} | "
                f"{item.get('category')} | {item.get('message')} | {snippet} |"
            )
    lines.append("")
    lines.append("## Use")
    lines.append("")
    lines.append("Treat each finding as a place to inspect the exchange: what the speaker wants, what they know, what risk they are managing, and whether the line changes the relationship or merely explains the plan.")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan dialogue and nearby narration for surface character-voice risks.")
    parser.add_argument("target", help="Markdown/text file to audit.")
    parser.add_argument("--character", action="append", help="Optional character name or id for profile context.")
    parser.add_argument("--max-dialogue-chars", type=int, default=90, help="Dialogue turn length threshold.")
    parser.add_argument("--output", default=None, help="Markdown report output path.")
    parser.add_argument("--json-output", default=None, help="JSON report output path.")
    args = parser.parse_args()

    target_path = resolve_target(args.target)
    text = target_path.read_text(encoding="utf-8-sig")
    findings = audit_text(text, args.max_dialogue_chars)
    profiles: list[dict[str, Any]] = []
    for character in args.character or []:
        profiles.extend(find_character_profiles(character))

    report = {
        "schema_version": "0.1",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "target": target_path.relative_to(ROOT).as_posix(),
        "max_dialogue_chars": args.max_dialogue_chars,
        "profiles": [{"id": item.get("id"), "name": item.get("name")} for item in profiles],
        "findings": findings,
        "boundary": "temporary surface evidence for character voice review; not canon",
    }

    markdown_output = args.output or configured_default("voice_audit_markdown_output", DEFAULT_MARKDOWN)
    json_output = args.json_output or configured_default("voice_audit_json_output", DEFAULT_JSON)
    markdown_path = resolve_output(markdown_output)
    json_path = resolve_output(json_output)
    markdown_path.write_text(
        render_markdown(
            target=target_path.relative_to(ROOT).as_posix(),
            findings=findings,
            profiles=profiles,
            max_dialogue_chars=args.max_dialogue_chars,
        ),
        encoding="utf-8-sig",
    )
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8-sig")
    print(f"voice audit -> {markdown_path}")
    print(f"voice audit json -> {json_path}")
    print(f"findings: {len(findings)}")


if __name__ == "__main__":
    main()
