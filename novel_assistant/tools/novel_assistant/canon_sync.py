from __future__ import annotations

import argparse
import copy
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
KB_ROOT = ROOT / "novel_assistant/knowledge_base"
REBUILD_SCRIPT = ROOT / "novel_assistant/tools/novel_assistant/rebuild_all.py"

LAYER_ROUTES = {
    "character_baseline": [
        "novel_assistant/knowledge_base/characters/<character_id>.json",
        "novel_assistant/knowledge_base/voice_library/characters.json",
    ],
    "relationship_baseline": [
        "novel_assistant/knowledge_base/voice_library/characters.json",
        "novel_assistant/knowledge_base/characters/<character_id>.json",
    ],
    "faction_definition": ["novel_assistant/knowledge_base/factions/factions.json"],
    "terminology": [
        "novel_assistant/knowledge_base/glossary/glossary.json",
        "novel_assistant/knowledge_base/entities.json",
    ],
    "knowledge_boundary": ["novel_assistant/knowledge_base/knowledge_boundaries/volume_01.json"],
    "draft_continuity": [
        "novel_assistant/knowledge_base/timelines/volume_01.json",
        "novel_assistant/knowledge_base/timeline_positions/volume_01.json",
    ],
    "information_boundary": [
        "novel_assistant/knowledge_base/info_debts/volume_01.json",
        "novel_assistant/knowledge_base/foreshadowing/volume_01.json",
    ],
    "historical_reference": [
        "novel_assistant/knowledge_base/sources.json",
        "novel_assistant/knowledge_base/glossary/glossary.json",
    ],
}

ROUTE_HINTS = {
    "character_baseline": ["性格", "人物", "声口", "能力", "代价", "反应", "习惯", "baseline", "voice"],
    "relationship_baseline": ["关系", "信任", "父", "母", "师", "上司", "下属", "债", "relationship"],
    "faction_definition": ["势力", "机构", "教会", "商会", "阵营", "制度", "faction", "institution"],
    "terminology": ["术语", "名字", "称谓", "别名", "alias", "term"],
    "knowledge_boundary": ["知道", "不知道", "误判", "隐瞒", "信息边界", "knowledge"],
    "draft_continuity": ["时间线", "位置", "章节", "已经发生", "当前稿", "continuity"],
    "information_boundary": ["伏笔", "信息债", "揭示", "读者知道", "payoff"],
    "historical_reference": ["历史", "来源", "史料", "制度机制", "参考", "source"],
}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8-sig")


def normalize_path(value: str) -> str:
    return value.replace("\\", "/").strip("/")


def resolve_kb_path(value: str) -> Path:
    path = ROOT / normalize_path(value)
    resolved = path.resolve()
    kb_resolved = KB_ROOT.resolve()
    if not str(resolved).startswith(str(kb_resolved)):
        raise ValueError(f"refusing to edit outside knowledge_base: {value}")
    if path.suffix.lower() != ".json":
        raise ValueError("canon_sync.py only edits JSON knowledge files")
    return path


def parse_value(raw: str) -> Any:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw


def split_field(expr: str) -> list[tuple[str, tuple[str, str] | None]]:
    parts: list[tuple[str, tuple[str, str] | None]] = []
    for raw in expr.split("."):
        match = re.fullmatch(r"([A-Za-z0-9_\-]+)(?:\[([A-Za-z0-9_\-]+)=([^\]]+)\])?", raw)
        if not match:
            raise ValueError(f"unsupported field segment: {raw}")
        key = match.group(1)
        selector = (match.group(2), match.group(3)) if match.group(2) else None
        parts.append((key, selector))
    return parts


def select_list_item(values: Any, selector: tuple[str, str]) -> dict[str, Any]:
    if not isinstance(values, list):
        raise ValueError("selector can only be used on a list")
    key, expected = selector
    for item in values:
        if isinstance(item, dict) and str(item.get(key)) == expected:
            return item
    raise ValueError(f"no list item matches {key}={expected}")


def resolve_parent(data: Any, field: str) -> tuple[Any, str]:
    parts = split_field(field)
    current = data
    for key, selector in parts[:-1]:
        if not isinstance(current, dict) or key not in current:
            raise ValueError(f"field path does not exist: {key}")
        current = current[key]
        if selector:
            current = select_list_item(current, selector)
    final_key, final_selector = parts[-1]
    if final_selector:
        if not isinstance(current, dict) or final_key not in current:
            raise ValueError(f"field path does not exist: {final_key}")
        return select_list_item(current[final_key], final_selector), ""
    return current, final_key


def update_value(data: Any, field: str, value: Any, mode: str) -> tuple[Any, Any, bool]:
    parent, key = resolve_parent(data, field)
    if key == "":
        raise ValueError("field must end at a value, not a selected object")
    if not isinstance(parent, dict):
        raise ValueError("field parent is not an object")
    old_value = parent.get(key)
    old_snapshot = copy.deepcopy(old_value)
    if mode == "set":
        changed = old_value != value
        parent[key] = value
    elif mode == "append":
        values = old_value
        if values is None:
            values = []
            parent[key] = values
        if not isinstance(values, list):
            raise ValueError("append mode requires a list field")
        changed = value not in values
        if changed:
            values.append(value)
    elif mode == "merge":
        if not isinstance(value, dict):
            raise ValueError("merge mode requires a JSON object value")
        if old_value is None:
            parent[key] = {}
            old_value = parent[key]
        if not isinstance(old_value, dict):
            raise ValueError("merge mode requires an object field")
        changed = False
        for merge_key, merge_value in value.items():
            if old_value.get(merge_key) != merge_value:
                old_value[merge_key] = merge_value
                changed = True
    else:
        raise ValueError(f"unsupported mode: {mode}")
    return old_snapshot, parent.get(key), changed


def load_entities() -> list[dict[str, Any]]:
    path = KB_ROOT / "entities.json"
    if not path.exists():
        return []
    data = load_json(path)
    entities: list[dict[str, Any]] = []
    for group in ("characters", "factions", "locations", "terms"):
        for item in data.get(group, []):
            aliases = [item.get("name", "")]
            aliases.extend(item.get("aliases", []))
            entities.append(
                {
                    "id": item.get("id", item.get("name", "")),
                    "name": item.get("name", ""),
                    "group": group,
                    "aliases": [alias for alias in aliases if alias],
                }
            )
    return entities


def route_statement(statement: str, confirmed: bool) -> dict[str, Any]:
    entities = load_entities()
    entity_hits: list[dict[str, str]] = []
    for entity in entities:
        for alias in entity["aliases"]:
            if alias and alias in statement:
                entity_hits.append(
                    {
                        "id": entity["id"],
                        "name": entity["name"],
                        "group": entity["group"],
                        "matched_alias": alias,
                    }
                )
                break

    scores: dict[str, int] = {layer: 0 for layer in LAYER_ROUTES}
    for layer, hints in ROUTE_HINTS.items():
        for hint in hints:
            if hint and hint in statement:
                scores[layer] += 2
    for hit in entity_hits:
        if hit["group"] == "characters":
            scores["character_baseline"] += 3
            scores["relationship_baseline"] += 1
        elif hit["group"] == "factions":
            scores["faction_definition"] += 3
        elif hit["group"] == "locations":
            scores["draft_continuity"] += 2
        elif hit["group"] == "terms":
            scores["terminology"] += 3

    candidates = []
    for layer, score in sorted(scores.items(), key=lambda item: (-item[1], item[0])):
        if score <= 0:
            continue
        candidates.append(
            {
                "canon_layer": layer,
                "score": score,
                "candidate_files": LAYER_ROUTES[layer],
                "reason": "matched entity or wording that usually belongs to this canon layer",
            }
        )
    if not candidates:
        candidates.append(
            {
                "canon_layer": "pending_confirmation",
                "score": 0,
                "candidate_files": [],
                "reason": "no safe target detected; keep it in conversation until the author confirms a concrete layer",
            }
        )

    return {
        "statement": statement,
        "confirmed": confirmed,
        "entity_hits": entity_hits,
        "candidates": candidates[:5],
        "action": "sync_allowed" if confirmed else "ask_one_minimal_confirmation",
        "minimal_confirmation": "这条要作为稳定设定写入知识库吗？" if not confirmed else None,
        "boundary": "This route report is advisory. The agent still chooses the smallest correct source file before editing.",
    }


def run_rebuild() -> tuple[int, str]:
    completed = subprocess.run(
        [sys.executable, str(REBUILD_SCRIPT)],
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    return completed.returncode, completed.stdout.strip()


def render_apply_report(
    *,
    path: Path,
    field: str,
    mode: str,
    reason: str,
    changed: bool,
    old_value: Any,
    new_value: Any,
    rebuild_output: str | None,
    unsynced: list[str],
) -> str:
    lines = [
        "# Canon Sync Report",
        "",
        f"- changed: {'yes' if changed else 'no'}",
        f"- file: `{path.relative_to(ROOT).as_posix()}`",
        f"- field: `{field}`",
        f"- mode: `{mode}`",
        f"- reason: {reason or 'not provided'}",
    ]
    if changed:
        lines.append(f"- old: {json.dumps(old_value, ensure_ascii=False)}")
        lines.append(f"- new: {json.dumps(new_value, ensure_ascii=False)}")
    if rebuild_output is not None:
        lines.append("- rebuild:")
        lines.append("```text")
        lines.append(rebuild_output)
        lines.append("```")
    if unsynced:
        lines.append("- not stored:")
        for item in unsynced:
            lines.append(f"  - {item}")
    else:
        lines.append("- not stored: none reported")
    return "\n".join(lines) + "\n"


def command_route(args: argparse.Namespace) -> int:
    print(json.dumps(route_statement(args.statement, args.confirmed), ensure_ascii=False, indent=2))
    return 0


def command_apply(args: argparse.Namespace) -> int:
    if not args.confirmed:
        print("这条仍像讨论材料；请先问作者一个极简确认，不写入知识库。")
        print("建议确认：这条要作为稳定设定写入知识库吗？")
        return 2

    path = resolve_kb_path(args.path)
    data = load_json(path)
    value = parse_value(args.value)
    old_value, new_value, changed = update_value(data, args.field, value, args.mode)
    if changed:
        write_json(path, data)

    rebuild_output = None
    if changed and not args.no_rebuild:
        code, output = run_rebuild()
        rebuild_output = output
        if code != 0:
            print(output)
            return code

    print(
        render_apply_report(
            path=path,
            field=args.field,
            mode=args.mode,
            reason=args.reason,
            changed=changed,
            old_value=old_value,
            new_value=new_value,
            rebuild_output=rebuild_output,
            unsynced=args.unsynced or [],
        )
    )
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Lightweight helper for confirmed canon synchronization."
    )
    subparsers = parser.add_subparsers(required=True)

    route = subparsers.add_parser("route", help="Suggest a canon layer and source target.")
    route.add_argument("statement", help="Author confirmation or correction text.")
    route.add_argument("--confirmed", action="store_true", help="Mark the statement as explicitly confirmed.")
    route.set_defaults(func=command_route)

    apply = subparsers.add_parser("apply", help="Apply a minimal JSON knowledge-base edit.")
    apply.add_argument("--path", required=True, help="Knowledge-base JSON path to edit.")
    apply.add_argument("--field", required=True, help="Dotted field path, with optional list selector like characters[id=char_ryan].voice_summary.")
    apply.add_argument("--value", required=True, help="JSON value or plain string.")
    apply.add_argument("--mode", choices=["set", "append", "merge"], default="set")
    apply.add_argument("--reason", default="", help="Why this confirmed detail belongs in this field.")
    apply.add_argument("--confirmed", action="store_true", help="Required before writing.")
    apply.add_argument("--no-rebuild", action="store_true", help="Skip rebuild_all.py after writing.")
    apply.add_argument("--unsynced", action="append", help="Confirmed or discussed content intentionally left out.")
    apply.set_defaults(func=command_apply)

    args = parser.parse_args()
    raise SystemExit(args.func(args))


if __name__ == "__main__":
    main()
