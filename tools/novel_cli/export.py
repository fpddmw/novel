from __future__ import annotations

import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit, urlunsplit

from . import config, store

GENERATED_NOTICE = "本文件由 `wiki/` 导出生成，是阅读视图，不是正本。请回到 `wiki/` 维护内容。"
UNCONFIRMED_PARAGRAPH_RE = re.compile(
    r"pending_confirmation|待确认方案|待确认设计|尚待作者确认|配席提案|工作提案"
)
UNCONFIRMED_NOTICE = "（本段含明确标注的待确认提案，阅读版暂不收录；原文保留在本条 Wiki 来源中。）"


def is_exportable(page: store.WikiPage) -> bool:
    if page.scope == "methodology" or page.kind in config.NON_EXPORT_KINDS:
        return False
    if page.status in config.PROJECTION_EXCLUDED_STATUSES:
        return False
    return True


def relative_link(target: str, source_path: Path, output_path: Path) -> str:
    target = target.strip("<>")
    url = urlsplit(target)
    if url.scheme or url.netloc or target.startswith(("/", "\\")):
        return target
    destination = (source_path.parent / unquote(url.path)).resolve() if url.path else source_path.resolve()
    relative = Path(os.path.relpath(destination, output_path.parent)).as_posix()
    return urlunsplit(("", "", relative, url.query, url.fragment))


def rewrite_relative_links(text: str, source_path: Path, output_path: Path) -> str:
    def replace(match: re.Match[str]) -> str:
        target = relative_link(match["target"], source_path, output_path)
        return f'{match["prefix"]}<{target}>{match["suffix"]}'

    pieces = store.CODE_SPAN_SPLIT_RE.split(text)
    return "".join(
        piece if idx % 2 else store.MARKDOWN_LINK_RE.sub(replace, piece)
        for idx, piece in enumerate(pieces)
    )


def redact_unconfirmed_paragraphs(text: str) -> str:
    return "\n\n".join(
        UNCONFIRMED_NOTICE if UNCONFIRMED_PARAGRAPH_RE.search(paragraph) else paragraph
        for paragraph in re.split(r"\n[ \t]*\n", text)
    )


def render_page_entry(page: store.WikiPage, output_path: Path) -> list[str]:
    aliases = "、".join(page.aliases[:6]) or "无"
    source_link = relative_link("", page.abs_path, output_path)
    source = f"[{page.path}](<{source_link}>)"
    lines = [
        f"## {page.title}",
        "",
        f"- id: `{page.id}`",
        f"- 类型/状态/范围：`{page.kind}` / `{page.status}` / `{page.scope}`",
        f"- 别名：{aliases}",
        f"- Wiki 来源：{source}",
        "",
    ]
    body = redact_unconfirmed_paragraphs(page.body.strip())
    body = store.WIKILINK_RE.sub(lambda m: m.group(2) or m.group(1), body)
    body = rewrite_relative_links(body, page.abs_path, output_path)
    body_lines = body.splitlines()
    if body_lines and re.match(r"^#\s+", body_lines[0]):
        body_lines = body_lines[1:]
    body = "\n".join(body_lines).strip()
    body = re.sub(r"^(#{2,5})\s+", lambda m: "#" + m.group(1) + " ", body, flags=re.MULTILINE)
    if body:
        lines.extend([body, ""])
    return lines


def render_volume(title: str, pages: list[store.WikiPage], output_path: Path) -> str:
    lines = [
        f"# {title}",
        "",
        f"- generated_at: {datetime.now().isoformat(timespec='seconds')}",
        f"- boundary: {GENERATED_NOTICE}",
        "",
        "已采用的规划保留原有状态；待确认、临时、废弃条目及明确标注的候选段落不收入本阅读版。",
        "",
    ]
    if not pages:
        lines.append("暂无可导出页面。")
    for page in pages:
        lines.extend(render_page_entry(page, output_path))
    return "\n".join(lines).rstrip() + "\n"


def strip_timestamp(text: str) -> str:
    return re.sub(r"^- generated_at:.*\n", "", text, flags=re.MULTILINE).strip()


def export_all(*, root: Path = config.ROOT, wiki_root: Path | None = None, check: bool = False) -> dict[str, Any]:
    pages, errors = store.load_wiki_pages(root=root, wiki_root=wiki_root)
    if errors:
        raise ValueError("Wiki export stopped: " + "; ".join(errors))

    supported_kinds = set().union(*(kinds for _, kinds, _ in config.PROJECTION_GROUPS.values()))
    export_pages: list[store.WikiPage] = []
    for page in pages:
        if not is_exportable(page):
            continue
        if page.status not in config.PROJECTION_STATUSES:
            raise ValueError(f"Unknown Wiki status for export: {page.id} / {page.status}")
        if page.kind not in supported_kinds:
            raise ValueError(f"Unmapped Wiki kind for export: {page.id} / {page.kind}")
        export_pages.append(page)

    written: dict[str, str] = {}
    unchanged: dict[str, str] = {}
    stale: dict[str, str] = {}
    counts: dict[str, int] = {}

    for key, (title, kinds, rel_output) in config.PROJECTION_GROUPS.items():
        group = sorted(
            (p for p in export_pages if p.kind in kinds),
            key=lambda p: (p.kind, p.title),
        )
        out_path = root / rel_output
        rendered = render_volume(title, group, out_path)
        counts[rel_output] = len(group)
        current = out_path.read_text(encoding="utf-8-sig") if out_path.exists() else None
        if current is not None and strip_timestamp(current) == strip_timestamp(rendered):
            unchanged[key] = rel_output
        elif check:
            stale[key] = rel_output
        else:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(rendered, encoding="utf-8")
            written[key] = rel_output

    return {
        "written": written,
        "unchanged": unchanged,
        "stale": stale,
        "counts": counts,
        "boundary": GENERATED_NOTICE,
    }
