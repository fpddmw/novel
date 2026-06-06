from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = Path(__file__).with_name("config.json")
GENERATED_NOTICE = "本文件由 Wiki 导出生成，是阅读视图，不是正本。请回到 `novel_assistant/knowledge_base/wiki/` 维护内容。"
MANAGED_BLOCK_PATTERN = re.compile(
    r"<!--\s*wiki:begin\s+([A-Za-z0-9_\-]+)\s*-->(.*?)<!--\s*wiki:end\s+\1\s*-->",
    re.DOTALL,
)


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def normalize_path(value: str) -> str:
    return value.replace("\\", "/").strip("/")


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def load_wiki() -> dict[str, Any]:
    import build_wiki_index

    return build_wiki_index.load_or_build(load_json(CONFIG_PATH))


def page_map(wiki: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {page["id"]: page for page in wiki.get("pages", [])}


def non_meta(page: dict[str, Any]) -> bool:
    return page.get("scope") != "methodology" and page.get("kind") not in {"agent_memory", "author_preference", "guide"}


def clean_excerpt(text: str, limit: int = 360) -> str:
    text = re.sub(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|([^\]]+))?\]\]", lambda m: m.group(2) or m.group(1), text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def section_after_heading(text: str, heading: str, limit: int = 520) -> str:
    lines = text.splitlines()
    start = None
    current_level = 0
    for index, line in enumerate(lines):
        match = re.match(r"^(#{2,4})\s+(.+?)\s*$", line)
        if match and match.group(2).strip() == heading:
            start = index + 1
            current_level = len(match.group(1))
            break
    if start is None:
        return ""
    collected: list[str] = []
    for line in lines[start:]:
        match = re.match(r"^(#{1,4})\s+(.+?)\s*$", line)
        if match and len(match.group(1)) <= current_level:
            break
        collected.append(line)
    return clean_excerpt("\n".join(collected), limit)


def page_line(page: dict[str, Any], *, include_sections: bool = False) -> list[str]:
    aliases = "、".join(page.get("aliases", [])[:6]) or "无"
    lines = [
        f"## {page.get('title')}",
        "",
        f"- id: `{page.get('id')}`",
        f"- 类型/状态/范围：`{page.get('kind')}` / `{page.get('status')}` / `{page.get('scope')}`",
        f"- 别名：{aliases}",
        f"- Wiki 来源：`{page.get('path')}`",
        "",
        page.get("summary") or clean_excerpt(page.get("text", "")),
        "",
    ]
    if include_sections:
        for heading in ("稳定基线", "第一卷开局边界", "当前稿边界", "日常功能", "公共可见性", "可用机制", "写作边界"):
            content = section_after_heading(page.get("text", ""), heading)
            if content:
                lines.extend([f"**{heading}**", "", content, ""])
    return lines


def render_document(title: str, pages: list[dict[str, Any]], *, include_sections: bool = False) -> str:
    lines = [
        f"# {title}",
        "",
        f"- generated_at: {datetime.now().isoformat(timespec='seconds')}",
        f"- boundary: {GENERATED_NOTICE}",
        "",
    ]
    if not pages:
        lines.append("暂无可导出页面。")
    for page in pages:
        lines.extend(page_line(page, include_sections=include_sections))
    return "\n".join(lines).rstrip() + "\n"


def projection_outputs(config: dict[str, Any]) -> dict[str, str]:
    return config.get(
        "wiki_projection_outputs",
        {
            "character_index": "设定相关/generated_character_index.md",
            "world_reference": "设定相关/generated_wiki_world_reference.md",
            "volume_01_reference": "第一卷/generated_volume_01_reference.md",
            "open_threads": "第一卷/generated_open_threads.md",
        },
    )


def write_output(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8-sig")


def export_all() -> dict[str, str]:
    config = load_json(CONFIG_PATH)
    wiki = load_wiki()
    pages = [page for page in wiki.get("pages", []) if non_meta(page)]
    outputs = projection_outputs(config)
    groups = {
        "character_index": (
            "Wiki 人物索引",
            [page for page in pages if page.get("kind") == "character"],
            True,
        ),
        "world_reference": (
            "Wiki 世界与机制参考",
            [page for page in pages if page.get("kind") in {"location", "mechanism", "world_reference", "practice", "institution", "social_role", "term"}],
            True,
        ),
        "volume_01_reference": (
            "第一卷 Wiki 参考",
            [page for page in pages if page.get("scope") == "volume_01"],
            True,
        ),
        "open_threads": (
            "第一卷剧情线与开放线程",
            [page for page in pages if page.get("kind") in {"plot_thread", "thread", "event"}],
            True,
        ),
    }
    written: dict[str, str] = {}
    for key, (title, group_pages, include_sections) in groups.items():
        path = ROOT / normalize_path(outputs[key])
        group_pages = sorted(group_pages, key=lambda page: (page.get("kind", ""), page.get("title", "")))
        write_output(path, render_document(title, group_pages, include_sections=include_sections))
        written[key] = rel(path)
    return written


def render_block(page: dict[str, Any]) -> str:
    body = "\n".join(page_line(page, include_sections=True)).rstrip()
    return f"<!-- wiki:begin {page['id']} -->\n{body}\n<!-- wiki:end {page['id']} -->"


def command_export(args: argparse.Namespace) -> int:
    written = export_all()
    print(json.dumps({"written": written, "boundary": GENERATED_NOTICE}, ensure_ascii=False, indent=2))
    return 0


def command_block(args: argparse.Namespace) -> int:
    wiki = load_wiki()
    pages = page_map(wiki)
    if args.page_id not in pages:
        raise SystemExit(f"unknown Wiki page id: {args.page_id}")
    path = ROOT / normalize_path(args.path)
    if not path.exists():
        raise SystemExit(f"file does not exist: {args.path}")
    text = path.read_text(encoding="utf-8-sig")
    block = render_block(pages[args.page_id])
    found = False

    def replace(match: re.Match[str]) -> str:
        nonlocal found
        if match.group(1) == args.page_id:
            found = True
            return block
        return match.group(0)

    updated = MANAGED_BLOCK_PATTERN.sub(replace, text)
    if not found:
        if not args.insert:
            raise SystemExit(f"managed block not found for {args.page_id}; use --insert to append one")
        updated = text.rstrip() + "\n\n" + block + "\n"
    if args.dry_run:
        print(updated)
        return 0
    path.write_text(updated, encoding="utf-8-sig")
    print(json.dumps({"updated": rel(path), "page_id": args.page_id, "inserted": not found}, ensure_ascii=False, indent=2))
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Export Wiki pages into author-facing generated reference documents.")
    subparsers = parser.add_subparsers(required=True)

    export = subparsers.add_parser("export-all", help="Generate all configured Wiki projection documents.")
    export.set_defaults(func=command_export)

    block = subparsers.add_parser("update-block", help="Safely update or insert one managed Wiki block in a document.")
    block.add_argument("--path", required=True)
    block.add_argument("--page-id", required=True)
    block.add_argument("--insert", action="store_true")
    block.add_argument("--dry-run", action="store_true")
    block.set_defaults(func=command_block)

    args = parser.parse_args()
    raise SystemExit(args.func(args))


if __name__ == "__main__":
    main()
