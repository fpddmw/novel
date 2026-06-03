from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = Path(__file__).with_name("config.json")
AGENT_MEMORY_SCRIPT = Path(__file__).with_name("agent_memory.py")

KINDS = {
    "hard_canon",
    "wiki_update",
    "method_memory",
    "projection",
    "discard_suggestion",
}

ACTIVE_STATUSES = {"pending", "deferred"}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def normalize_path(value: str) -> str:
    return value.replace("\\", "/").strip("/")


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def stable_id(*parts: Any) -> str:
    raw = "\u241f".join(str(part) for part in parts).encode("utf-8")
    return hashlib.sha1(raw).hexdigest()[:12]


def inbox_path(config: dict[str, Any]) -> Path:
    return ROOT / normalize_path(config.get("persistence_inbox", "novel_assistant/reports/persistence_inbox/inbox.jsonl"))


def review_path(config: dict[str, Any]) -> Path:
    return ROOT / normalize_path(config.get("persistence_review_output", "novel_assistant/reports/persistence_inbox/review.md"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows)
    path.write_text(text + ("\n" if text else ""), encoding="utf-8-sig")


def load_items(config: dict[str, Any]) -> list[dict[str, Any]]:
    return read_jsonl(inbox_path(config))


def save_items(config: dict[str, Any], items: list[dict[str, Any]]) -> None:
    write_jsonl(inbox_path(config), items)


def split_tags(values: list[str] | None) -> list[str]:
    tags: list[str] = []
    for value in values or []:
        tags.extend(part.strip() for part in re.split(r"[,，、]", value) if part.strip())
    return sorted(set(tags))


def find_item(items: list[dict[str, Any]], item_id: str) -> dict[str, Any]:
    for item in items:
        if item.get("id") == item_id:
            return item
    raise SystemExit(f"candidate not found: {item_id}")


def command_add(args: argparse.Namespace) -> int:
    if args.kind not in KINDS:
        raise SystemExit(f"unsupported kind: {args.kind}")
    config = load_json(CONFIG_PATH)
    created_at = now()
    item = {
        "id": args.id or "pi_" + stable_id(created_at, args.kind, args.text, args.target),
        "created_at": created_at,
        "updated_at": created_at,
        "kind": args.kind,
        "status": args.status,
        "target": args.target,
        "source": args.source,
        "quote": args.quote,
        "text": args.text,
        "reason": args.reason,
        "risk": args.risk,
        "tags": split_tags(args.tag),
        "history": [{"at": created_at, "action": "add", "note": args.reason}],
        "boundary": "Persistence inbox is a low-authority review queue under reports/. It is not canon and must stay excluded from retrieval.",
    }
    if args.dry_run:
        print(json.dumps(item, ensure_ascii=False, indent=2))
        return 0
    items = load_items(config)
    if any(existing.get("id") == item["id"] for existing in items):
        raise SystemExit(f"candidate already exists: {item['id']}")
    items.append(item)
    save_items(config, items)
    print(json.dumps({"added": item["id"], "path": rel(inbox_path(config))}, ensure_ascii=False, indent=2))
    return 0


def active_items(items: list[dict[str, Any]], include_closed: bool) -> list[dict[str, Any]]:
    if include_closed:
        return items
    return [item for item in items if item.get("status") in ACTIVE_STATUSES]


def grouped(items: list[dict[str, Any]]) -> dict[str, dict[str, list[dict[str, Any]]]]:
    result: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(lambda: defaultdict(list))
    for item in items:
        result[item.get("kind", "unknown")][item.get("target") or "未指定目标"].append(item)
    return result


def command_list(args: argparse.Namespace) -> int:
    config = load_json(CONFIG_PATH)
    items = active_items(load_items(config), args.all)
    if args.json:
        print(json.dumps(items, ensure_ascii=False, indent=2))
        return 0
    groups = grouped(items)
    if not items:
        print("persistence inbox: no active candidates")
        return 0
    for kind in sorted(groups):
        print(f"\n[{kind}]")
        for target in sorted(groups[kind]):
            print(f"  {target}")
            for item in groups[kind][target]:
                print(f"    - {item.get('id')} [{item.get('status')}] {item.get('text')[:90]}")
    return 0


def render_item(item: dict[str, Any]) -> list[str]:
    lines = [
        f"### {item.get('id')} [{item.get('kind')}/{item.get('status')}]",
        "",
        f"- 建议目标：`{item.get('target') or '未指定'}`",
        f"- 来源：{item.get('source') or '未注明'}",
        f"- 原因：{item.get('reason') or '未注明'}",
        f"- 风险：{item.get('risk') or '未注明'}",
    ]
    tags = item.get("tags", [])
    if tags:
        lines.append("- 标签：" + "、".join(tags))
    if item.get("quote"):
        lines.extend(["", "引用：", "", "```text", str(item.get("quote")), "```"])
    lines.extend(["", "候选内容：", "", "```text", str(item.get("text", "")), "```", ""])
    return lines


def command_render(args: argparse.Namespace) -> int:
    config = load_json(CONFIG_PATH)
    items = active_items(load_items(config), args.all)
    output = ROOT / normalize_path(args.output) if args.output else review_path(config)
    lines = [
        "# Persistence Inbox Review",
        "",
        f"- generated_at: {now()}",
        "- boundary: this is a low-authority review queue, not canon, not retrieval truth.",
        "",
    ]
    if not items:
        lines.append("No active candidates.")
    for kind, targets in grouped(items).items():
        lines.append(f"## {kind}")
        lines.append("")
        for target, target_items in targets.items():
            lines.append(f"### Target: `{target}`")
            lines.append("")
            for item in target_items:
                lines.extend(render_item(item))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8-sig")
    print(f"review -> {output}")
    return 0


def update_status(items: list[dict[str, Any]], ids: list[str], status: str, note: str) -> None:
    stamp = now()
    for item_id in ids:
        item = find_item(items, item_id)
        item["status"] = status
        item["updated_at"] = stamp
        item.setdefault("history", []).append({"at": stamp, "action": status, "note": note})


def command_mark(args: argparse.Namespace) -> int:
    config = load_json(CONFIG_PATH)
    items = load_items(config)
    update_status(items, args.id, args.status, args.reason)
    save_items(config, items)
    print(json.dumps({"updated": args.id, "status": args.status}, ensure_ascii=False, indent=2))
    return 0


def wiki_page_by_id(page_id_or_path: str) -> Path | None:
    import build_wiki_index

    config = load_json(CONFIG_PATH)
    wiki = build_wiki_index.load_or_build(config)
    normalized = normalize_path(page_id_or_path)
    for page in wiki.get("pages", []):
        if page.get("id") == page_id_or_path or normalize_path(page.get("path", "")) == normalized:
            return ROOT / normalize_path(page["path"])
    return None


def append_wiki_note(path: Path, item: dict[str, Any], heading: str) -> None:
    stamp = now()
    note = f"""

## {heading} {stamp}

> 来源候选：`{item.get('id')}`；原始来源：{item.get('source') or '未注明'}

{item.get('text', '').strip()}
"""
    path.write_text(path.read_text(encoding="utf-8-sig").rstrip() + note + "\n", encoding="utf-8-sig")


def create_wiki_page(path: Path, item: dict[str, Any], args: argparse.Namespace) -> None:
    if not args.title or not args.kind or not args.scope:
        raise SystemExit("creating a new Wiki page requires --title, --kind, and --scope")
    wiki_root = (ROOT / "novel_assistant/knowledge_base/wiki").resolve()
    resolved = path.resolve()
    if not str(resolved).startswith(str(wiki_root)):
        raise SystemExit("new Wiki pages must stay under novel_assistant/knowledge_base/wiki")
    page_id = args.page_id or path.stem
    text = f"""---
id: {page_id}
title: {args.title}
kind: {args.kind}
status: {args.page_status}
scope: {args.scope}
aliases: []
links: []
source_refs: []
updated: {now()}
---
# {args.title}

{item.get('text', '').strip()}
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8-sig")


def run_rebuild() -> tuple[int, str]:
    completed = subprocess.run(
        [sys.executable, str(Path(__file__).with_name("rebuild_all.py"))],
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    return completed.returncode, completed.stdout.strip()


def command_promote_memory(args: argparse.Namespace) -> int:
    if not args.confirmed:
        print("refusing to promote memory without --confirmed")
        return 2
    config = load_json(CONFIG_PATH)
    items = load_items(config)
    item = find_item(items, args.id)
    title = args.title or item.get("target") or item.get("text", "")[:40] or item["id"]
    memory_id = args.memory_id or re.sub(r"[^A-Za-z0-9_\-]+", "-", title.lower()).strip("-") or item["id"]
    completed = subprocess.run(
        [
            sys.executable,
            str(AGENT_MEMORY_SCRIPT),
            "propose",
            "--title",
            title,
            "--id",
            memory_id,
            "--principle",
            item.get("text", ""),
            "--rationale",
            item.get("reason", ""),
            "--status",
            args.memory_status,
        ]
        + sum((["--evidence", value] for value in [item.get("quote") or item.get("source") or "persistence inbox"]), []),
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    if completed.returncode != 0:
        print(completed.stdout)
        return completed.returncode
    update_status(items, [args.id], "promoted", "promoted to agent memory")
    save_items(config, items)
    print(completed.stdout.strip())
    return 0


def command_promote_wiki_note(args: argparse.Namespace) -> int:
    if not args.confirmed:
        print("refusing to promote Wiki note without --confirmed")
        return 2
    config = load_json(CONFIG_PATH)
    items = load_items(config)
    item = find_item(items, args.id)
    target = args.target or item.get("target", "")
    path = wiki_page_by_id(target) if target else None
    if path:
        append_wiki_note(path, item, args.heading)
    else:
        if not target:
            raise SystemExit("missing --target or candidate target")
        path = ROOT / normalize_path(target)
        create_wiki_page(path, item, args)
    update_status(items, [args.id], "promoted", f"promoted to {rel(path)}")
    save_items(config, items)
    if not args.no_rebuild:
        code, output = run_rebuild()
        if code != 0:
            print(output)
            return code
    print(json.dumps({"promoted": args.id, "path": rel(path)}, ensure_ascii=False, indent=2))
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Low-authority persistence candidate inbox.")
    subparsers = parser.add_subparsers(required=True)

    add = subparsers.add_parser("add", help="Add a persistence candidate without writing canon.")
    add.add_argument("--kind", required=True, choices=sorted(KINDS))
    add.add_argument("--text", required=True)
    add.add_argument("--target", default="")
    add.add_argument("--source", default="")
    add.add_argument("--quote", default="")
    add.add_argument("--reason", default="")
    add.add_argument("--risk", default="")
    add.add_argument("--status", default="pending", choices=["pending", "deferred", "discarded", "promoted"])
    add.add_argument("--tag", action="append")
    add.add_argument("--id", default="")
    add.add_argument("--dry-run", action="store_true")
    add.set_defaults(func=command_add)

    list_cmd = subparsers.add_parser("list", help="List inbox candidates.")
    list_cmd.add_argument("--all", action="store_true")
    list_cmd.add_argument("--json", action="store_true")
    list_cmd.set_defaults(func=command_list)

    render = subparsers.add_parser("render", help="Render a batch review Markdown document.")
    render.add_argument("--all", action="store_true")
    render.add_argument("--output", default="")
    render.set_defaults(func=command_render)

    mark = subparsers.add_parser("mark", help="Set candidate status without deleting history.")
    mark.add_argument("id", nargs="+")
    mark.add_argument("--status", required=True, choices=["pending", "deferred", "discarded", "promoted"])
    mark.add_argument("--reason", default="")
    mark.set_defaults(func=command_mark)

    promote_memory = subparsers.add_parser("promote-memory", help="Promote a confirmed methodology candidate to Wiki meta memory.")
    promote_memory.add_argument("id")
    promote_memory.add_argument("--confirmed", action="store_true")
    promote_memory.add_argument("--title", default="")
    promote_memory.add_argument("--memory-id", default="")
    promote_memory.add_argument("--memory-status", default="observing", choices=["observing", "stable", "pending_confirmation"])
    promote_memory.set_defaults(func=command_promote_memory)

    promote_wiki = subparsers.add_parser("promote-wiki-note", help="Promote a confirmed candidate into a Wiki page.")
    promote_wiki.add_argument("id")
    promote_wiki.add_argument("--confirmed", action="store_true")
    promote_wiki.add_argument("--target", default="")
    promote_wiki.add_argument("--heading", default="Approved Note")
    promote_wiki.add_argument("--title", default="")
    promote_wiki.add_argument("--kind", default="")
    promote_wiki.add_argument("--scope", default="")
    promote_wiki.add_argument("--page-id", default="")
    promote_wiki.add_argument("--page-status", default="current_draft")
    promote_wiki.add_argument("--no-rebuild", action="store_true")
    promote_wiki.set_defaults(func=command_promote_wiki_note)

    args = parser.parse_args()
    raise SystemExit(args.func(args))


if __name__ == "__main__":
    main()
