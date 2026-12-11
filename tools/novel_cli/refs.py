from __future__ import annotations

import re
from datetime import date
from pathlib import Path
from typing import Any

from . import config, store


def find_refs(target: str, *, root: Path = config.ROOT, wiki_root: Path | None = None) -> dict[str, Any]:
    pages, _ = store.load_wiki_pages(root=root, wiki_root=wiki_root)
    page_by_id = {p.id: p for p in pages}
    target_page = page_by_id.get(target)
    search_terms = [target]
    if target_page:
        search_terms.append(target_page.title)

    frontmatter_links: list[str] = []
    wikilinks: list[dict[str, Any]] = []
    mentions: list[dict[str, Any]] = []

    for page in pages:
        if target in page.links and page.id != target:
            frontmatter_links.append(page.path)

    for path in store.iter_active_markdown_files(root=root):
        rel = store.rel_posix(path, root)
        if target_page and rel == target_page.path:
            continue
        try:
            lines = path.read_text(encoding="utf-8-sig").splitlines()
        except UnicodeDecodeError:
            continue
        for lineno, line in enumerate(lines, 1):
            if f"[[{target}]]" in line or f"[[{target}|" in line or f"[[{target}#" in line:
                wikilinks.append({"path": rel, "line": lineno, "text": line.strip()[:140]})
            elif any(term in line for term in search_terms):
                mentions.append({"path": rel, "line": lineno, "text": line.strip()[:140]})

    return {
        "target": target,
        "resolved_path": target_page.path if target_page else None,
        "frontmatter_links": frontmatter_links,
        "wikilinks": wikilinks,
        "mentions": mentions[:60],
        "total_mentions": len(mentions),
    }


def rename_id(
    old_id: str,
    new_id: str,
    *,
    root: Path = config.ROOT,
    wiki_root: Path | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    pages, _ = store.load_wiki_pages(root=root, wiki_root=wiki_root)
    ids = {p.id for p in pages}
    if old_id not in ids:
        raise ValueError(f"Source id not found: {old_id}")
    if new_id in ids and new_id != old_id:
        raise ValueError(f"Target id already exists: {new_id}")

    changed_files: list[str] = []
    id_line_re = re.compile(rf"^(id:\s*){re.escape(old_id)}(\s*)$", re.MULTILINE)
    wl_re = re.compile(rf"\[\[{re.escape(old_id)}(?=[#|\]] )?|\[\[{re.escape(old_id)}(?=[#|\]])")
    link_token_re = re.compile(rf"(?<=[,\[\s]){re.escape(old_id)}(?=[,\]\s])")

    for path in store.iter_active_markdown_files(root=root):
        try:
            text = path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            continue
        updated = text
        fm_match = store.FRONTMATTER_RE.match(updated)
        if fm_match:
            fm = fm_match.group(1)
            new_fm = id_line_re.sub(rf"\g<1>{new_id}\g<2>", fm)
            # Replace inside links: [...]
            new_fm_lines = []
            for line in new_fm.splitlines():
                if line.startswith("links:"):
                    line = link_token_re.sub(new_id, line)
                new_fm_lines.append(line)
            new_fm = "\n".join(new_fm_lines)
            if new_fm != fm:
                updated = f"---\n{new_fm}\n---\n" + updated[fm_match.end():]
        updated = re.sub(rf"\[\[{re.escape(old_id)}(?=[#|\]])", f"[[{new_id}", updated)
        if updated != text:
            changed_files.append(store.rel_posix(path, root))
            if not dry_run:
                path.write_text(updated, encoding="utf-8")

    return {
        "old_id": old_id,
        "new_id": new_id,
        "dry_run": dry_run,
        "changed_files": changed_files,
    }


def touch_pages(
    paths: list[str],
    *,
    root: Path = config.ROOT,
    today: str | None = None,
    sync_links: bool = True,
) -> dict[str, Any]:
    stamp = today or date.today().isoformat()
    pages, _ = store.load_wiki_pages(root=root)
    valid_ids = {p.id for p in pages}
    updated_files: list[str] = []

    for raw in paths:
        path = Path(raw)
        if not path.is_absolute():
            path = (root / raw).resolve()
        if not path.exists():
            raise FileNotFoundError(f"File not found: {raw}")
        text = path.read_text(encoding="utf-8-sig")
        fm_match = store.FRONTMATTER_RE.match(text)
        if not fm_match:
            continue
        fm = fm_match.group(1)
        body = text[fm_match.end():]
        lines = fm.splitlines()
        new_lines: list[str] = []
        has_updated = False
        has_links = False
        self_id = ""
        for line in lines:
            if line.startswith("id:"):
                self_id = line.split(":", 1)[1].strip()
        body_links = [t for t in store.extract_wikilinks(body) if t in valid_ids and t != self_id]

        for line in lines:
            if line.startswith("updated:"):
                new_lines.append(f"updated: {stamp}")
                has_updated = True
            elif sync_links and line.startswith("links:"):
                existing = store.parse_inline_list(line.split(":", 1)[1])
                merged: list[str] = []
                for item in existing + body_links:
                    if item and item != self_id and item not in merged:
                        merged.append(item)
                new_lines.append("links: [" + ", ".join(merged) + "]")
                has_links = True
            else:
                new_lines.append(line)

        if sync_links and not has_links and body_links:
            new_lines.append("links: [" + ", ".join(body_links) + "]")
        if not has_updated:
            new_lines.append(f"updated: {stamp}")

        new_text = "---\n" + "\n".join(new_lines) + "\n---\n" + body
        if new_text != text:
            path.write_text(new_text, encoding="utf-8")
            updated_files.append(store.rel_posix(path, root))

    return {"updated": stamp, "changed_files": updated_files}
