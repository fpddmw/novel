from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = Path(__file__).with_name("config.json")
DEFAULT_OUTPUT = "novel_assistant/reports/skill_call_log/skill_call_log.jsonl"


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def normalize_path(value: str) -> str:
    return value.replace("\\", "/").strip()


def output_path() -> Path:
    config = load_json(CONFIG_PATH)
    value = config.get("skill_call_log_output", DEFAULT_OUTPUT)
    return ROOT / normalize_path(value)


def stable_id(record: dict[str, Any]) -> str:
    raw = json.dumps(record, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha1(raw).hexdigest()[:12]


def read_records(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    records: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        records.append(json.loads(line))
    return records


def write_records(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(json.dumps(item, ensure_ascii=False, sort_keys=True) for item in records)
    path.write_text(text + ("\n" if text else ""), encoding="utf-8-sig")


def append_record(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8-sig") as handle:
        handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")


def command_add(args: argparse.Namespace) -> int:
    path = output_path()
    record = {
        "schema_version": "0.1",
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "request": args.request,
        "skills_read": args.skill or [],
        "tools_run": args.tool or [],
        "files_read": args.file or [],
        "outputs": args.output or [],
        "decision_summary": args.decision or "",
        "notes": args.note or "",
        "boundary": "Temporary audit record. It is not canon, not retrieval truth, and not a substitute for the answer.",
    }
    record["id"] = stable_id(record)
    append_record(path, record)
    print(json.dumps({"added": record["id"], "path": path.relative_to(ROOT).as_posix()}, ensure_ascii=False, indent=2))
    return 0


def command_list(args: argparse.Namespace) -> int:
    path = output_path()
    records = read_records(path)
    if args.limit > 0:
        records = records[-args.limit :]
    if args.json:
        print(json.dumps({"path": path.relative_to(ROOT).as_posix(), "records": records}, ensure_ascii=False, indent=2))
        return 0
    print(f"skill call log -> {path.relative_to(ROOT).as_posix()} ({len(records)} shown)")
    for item in records:
        print(f"- {item.get('id')} {item.get('created_at')}: {item.get('request', '')}")
        skills = ", ".join(item.get("skills_read", [])) or "(none recorded)"
        tools = ", ".join(item.get("tools_run", [])) or "(none recorded)"
        outputs = ", ".join(item.get("outputs", [])) or "(none recorded)"
        print(f"  skills: {skills}")
        print(f"  tools: {tools}")
        print(f"  outputs: {outputs}")
        if item.get("decision_summary"):
            print(f"  decision: {item['decision_summary']}")
    return 0


def command_clear(args: argparse.Namespace) -> int:
    path = output_path()
    if not args.yes:
        print("Refusing to clear without --yes.")
        return 2
    write_records(path, [])
    print(f"skill call log cleared -> {path.relative_to(ROOT).as_posix()}")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Record a temporary audit trail of project skill and tool use.")
    subparsers = parser.add_subparsers(required=True)

    add = subparsers.add_parser("add", help="Append one skill/tool usage audit record.")
    add.add_argument("--request", required=True, help="Short natural-language description of the user request.")
    add.add_argument("--skill", action="append", help="Skill file or capability name actually read/used.")
    add.add_argument("--tool", action="append", help="Project tool command actually run.")
    add.add_argument("--file", action="append", help="Relevant project file read for judgement.")
    add.add_argument("--output", action="append", help="Report, context pack, or other output path generated.")
    add.add_argument("--decision", default="", help="One-sentence summary of the judgement or outcome.")
    add.add_argument("--note", default="", help="Optional boundary note or caveat.")
    add.set_defaults(func=command_add)

    list_cmd = subparsers.add_parser("list", help="Show recent audit records.")
    list_cmd.add_argument("--limit", type=int, default=10, help="Number of recent records to show; 0 shows all.")
    list_cmd.add_argument("--json", action="store_true", help="Print JSON.")
    list_cmd.set_defaults(func=command_list)

    clear = subparsers.add_parser("clear", help="Clear the temporary audit log.")
    clear.add_argument("--yes", action="store_true", help="Confirm clearing the log.")
    clear.set_defaults(func=command_clear)

    args = parser.parse_args()
    raise SystemExit(args.func(args))


if __name__ == "__main__":
    main()
