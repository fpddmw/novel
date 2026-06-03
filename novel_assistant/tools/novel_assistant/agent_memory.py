from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = Path(__file__).with_name("config.json")
REBUILD_SCRIPT = ROOT / "novel_assistant/tools/novel_assistant/rebuild_all.py"


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def normalize_path(value: str) -> str:
    return value.replace("\\", "/").strip("/")


def slugify(value: str) -> str:
    text = re.sub(r"[^A-Za-z0-9_\-]+", "-", value.lower()).strip("-")
    if text:
        return text[:64].strip("-")
    return "memory_" + hashlib.sha1(value.encode("utf-8")).hexdigest()[:10]


def markdown_escape(value: str) -> str:
    return value.replace("\r\n", "\n").strip()


def memory_root(config: dict[str, Any]) -> Path:
    root = ROOT / normalize_path(config.get("agent_memory_root", "novel_assistant/knowledge_base/wiki/meta"))
    kb = (ROOT / "novel_assistant/knowledge_base").resolve()
    resolved = root.resolve()
    if not str(resolved).startswith(str(kb)):
        raise ValueError("agent memory must stay inside novel_assistant/knowledge_base")
    return root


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


def build_page(*, memory_id: str, title: str, principle: str, rationale: str, evidence: list[str], status: str) -> str:
    now = datetime.now().isoformat(timespec="seconds")
    evidence_block = "\n".join(f"- {markdown_escape(item)}" for item in evidence) if evidence else "- 暂无单独摘录。"
    rationale_text = markdown_escape(rationale) if rationale else "这条记忆用于帮助 agent 在后续创作讨论中保持方法论一致。"
    return f"""---
id: {memory_id}
title: {title}
kind: agent_memory
status: {status}
scope: methodology
aliases: []
links: []
source_refs: []
updated: {now}
---
# {title}

## Principle

{markdown_escape(principle)}

## Why It Matters

{rationale_text}

## Evidence

{evidence_block}

## Boundary

这是一条方法论记忆，不是世界设定、人物正典、剧情事实或章节修法。它只能帮助 agent 理解作者长期偏好；遇到具体文本时仍需要重新判断页面功能、材料状态和局部效果。
"""


def append_observation(path: Path, *, principle: str, rationale: str, evidence: list[str], status: str) -> None:
    now = datetime.now().isoformat(timespec="seconds")
    evidence_block = "\n".join(f"- {markdown_escape(item)}" for item in evidence) if evidence else "- 暂无单独摘录。"
    addition = f"""

## Observation {now}

**Status:** {status}

{markdown_escape(principle)}

**Why it matters:** {markdown_escape(rationale) if rationale else "继续作为方法论观察保留。"}

**Evidence**

{evidence_block}
"""
    path.write_text(path.read_text(encoding="utf-8-sig").rstrip() + addition + "\n", encoding="utf-8-sig")


def command_propose(args: argparse.Namespace) -> int:
    config = load_json(CONFIG_PATH)
    root = memory_root(config)
    root.mkdir(parents=True, exist_ok=True)
    slug = normalize_path(args.id or slugify(args.title))
    if "/" in slug or "\\" in slug:
        raise ValueError("memory id must be a single English file slug")
    memory_id = f"meta_{slug}"
    path = root / f"{slug}.md"
    evidence = args.evidence or []
    if args.dry_run:
        report = {
            "changed": "dry_run",
            "path": path.relative_to(ROOT).as_posix(),
            "status": args.status,
            "boundary": "agent memory stores methodology only; dry run made no filesystem changes",
        }
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0
    if path.exists() and args.append:
        append_observation(path, principle=args.principle, rationale=args.rationale, evidence=evidence, status=args.status)
        changed = "updated"
    elif path.exists() and not args.force:
        print(f"memory already exists: {path.relative_to(ROOT).as_posix()} (use --append or --force)")
        return 2
    else:
        path.write_text(
            build_page(
                memory_id=memory_id,
                title=args.title,
                principle=args.principle,
                rationale=args.rationale,
                evidence=evidence,
                status=args.status,
            ),
            encoding="utf-8-sig",
        )
        changed = "created"

    rebuild_output = ""
    if not args.no_rebuild:
        code, rebuild_output = run_rebuild()
        if code != 0:
            print(rebuild_output)
            return code

    report = {
        "changed": changed,
        "path": path.relative_to(ROOT).as_posix(),
        "status": args.status,
        "boundary": "agent memory stores methodology only; it is not canon and not a scene decision archive",
        "rebuild": rebuild_output,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Persist cautious agent methodology memory into the Wiki meta layer.")
    subparsers = parser.add_subparsers(required=True)

    propose = subparsers.add_parser("propose", help="Create or append a methodology-level memory page.")
    propose.add_argument("--title", required=True, help="Human-readable memory title.")
    propose.add_argument("--principle", required=True, help="Abstract principle to remember. Do not paste one-off scene advice.")
    propose.add_argument("--rationale", default="", help="Why this principle improves future assistant judgement.")
    propose.add_argument("--evidence", action="append", help="Short supporting observation or author statement.")
    propose.add_argument("--id", default="", help="Optional English file slug.")
    propose.add_argument("--status", default="observing", choices=["observing", "stable", "pending_confirmation"], help="Memory maturity.")
    propose.add_argument("--append", action="store_true", help="Append an observation if the page exists.")
    propose.add_argument("--force", action="store_true", help="Replace an existing memory page.")
    propose.add_argument("--dry-run", action="store_true", help="Show the target memory page without writing it.")
    propose.add_argument("--no-rebuild", action="store_true", help="Skip rebuild_all.py after writing.")
    propose.set_defaults(func=command_propose)

    args = parser.parse_args()
    raise SystemExit(args.func(args))


if __name__ == "__main__":
    main()
