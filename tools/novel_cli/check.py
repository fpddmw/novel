from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit

from . import config, export, store


def check_workspace(
    *,
    root: Path = config.ROOT,
    wiki_root: Path | None = None,
    check_export: bool = False,
) -> dict[str, Any]:
    pages, parse_errors = store.load_wiki_pages(root=root, wiki_root=wiki_root)
    page_by_id: dict[str, store.WikiPage] = {}
    duplicate_ids: list[dict[str, Any]] = []
    invalid_schema: list[dict[str, str]] = []

    for page in pages:
        if page.id in page_by_id:
            duplicate_ids.append({
                "id": page.id,
                "paths": [page_by_id[page.id].path, page.path],
            })
        else:
            page_by_id[page.id] = page
        if page.status not in config.VALID_STATUSES:
            invalid_schema.append({"path": page.path, "field": "status", "value": page.status})
        if page.kind not in config.ALL_VALID_KINDS:
            invalid_schema.append({"path": page.path, "field": "kind", "value": page.kind})

    # Wiki links (frontmatter links + body [[...]]) and orphan detection
    broken_wikilinks: list[dict[str, str]] = []
    inbound: dict[str, set[str]] = defaultdict(set)
    outbound: dict[str, set[str]] = defaultdict(set)

    for page in pages:
        for target in page.all_links:
            if target not in page_by_id:
                broken_wikilinks.append({"source": page.path, "source_id": page.id, "target": target})
            elif target != page.id:
                outbound[page.id].add(target)
                inbound[target].add(page.id)

    orphan_pages: list[dict[str, str]] = []
    for page in pages:
        if page.kind == "guide":
            continue
        if not inbound.get(page.id) and not outbound.get(page.id):
            orphan_pages.append({"id": page.id, "title": page.title, "path": page.path})

    # Alias collisions (among titles + aliases across all Wiki pages)
    alias_owners: dict[str, list[store.WikiPage]] = defaultdict(list)
    for page in pages:
        seen_names: set[str] = set()
        for name in [page.title] + page.aliases:
            norm = name.strip()
            if norm and norm not in seen_names:
                seen_names.add(norm)
                alias_owners[norm].append(page)

    alias_collisions: list[dict[str, Any]] = []
    for alias, owners in sorted(alias_owners.items()):
        if len(owners) > 1:
            alias_collisions.append({
                "alias": alias,
                "pages": [{"id": p.id, "title": p.title, "path": p.path} for p in owners],
            })

    # Active Markdown relative link check & UTF-8 encoding check
    broken_relative_links: list[dict[str, str]] = []
    encoding_errors: list[dict[str, str]] = []
    active_files = store.iter_active_markdown_files(root=root)

    for path in active_files:
        rel = store.rel_posix(path, root)
        try:
            text = path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError as exc:
            encoding_errors.append({"path": rel, "error": str(exc)})
            continue
        if "\x00" in text:
            encoding_errors.append({"path": rel, "error": "contains NUL byte"})
        for raw_target in store.extract_markdown_links(text):
            url = urlsplit(raw_target)
            if url.scheme or url.netloc or not url.path:
                continue
            if raw_target.startswith(("/", "\\")):
                continue
            dest = (path.parent / unquote(url.path)).resolve()
            if not dest.exists():
                broken_relative_links.append({"source": rel, "target": raw_target})

    export_stale: dict[str, str] = {}
    export_error: str | None = None
    if check_export:
        try:
            res = export.export_all(root=root, wiki_root=wiki_root, check=True)
            export_stale = res.get("stale", {})
        except Exception as exc:
            export_error = str(exc)

    ok = not any([
        parse_errors,
        duplicate_ids,
        invalid_schema,
        broken_wikilinks,
        orphan_pages,
        alias_collisions,
        broken_relative_links,
        encoding_errors,
        export_stale,
        export_error,
    ])

    return {
        "ok": ok,
        "stats": {
            "wiki_pages": len(pages),
            "active_markdown_files": len(active_files),
            "parse_errors": len(parse_errors),
            "duplicate_ids": len(duplicate_ids),
            "invalid_schema": len(invalid_schema),
            "broken_wikilinks": len(broken_wikilinks),
            "orphan_pages": len(orphan_pages),
            "alias_collisions": len(alias_collisions),
            "broken_relative_links": len(broken_relative_links),
            "encoding_errors": len(encoding_errors),
            "export_stale": len(export_stale),
        },
        "parse_errors": parse_errors,
        "duplicate_ids": duplicate_ids,
        "invalid_schema": invalid_schema,
        "broken_wikilinks": broken_wikilinks,
        "orphan_pages": orphan_pages,
        "alias_collisions": alias_collisions,
        "broken_relative_links": broken_relative_links,
        "encoding_errors": encoding_errors,
        "export_stale": export_stale,
        "export_error": export_error,
    }


def format_report(report: dict[str, Any]) -> str:
    stats = report["stats"]
    lines = [
        f"Check status: {'PASS' if report['ok'] else 'FAIL'}",
        (
            f"Wiki pages: {stats['wiki_pages']} | Active md files: {stats['active_markdown_files']} | "
            f"Broken wikilinks: {stats['broken_wikilinks']} | Broken rel links: {stats['broken_relative_links']} | "
            f"Orphans: {stats['orphan_pages']} | Alias collisions: {stats['alias_collisions']} | "
            f"Export stale: {stats['export_stale']}"
        ),
    ]
    if report["parse_errors"]:
        lines.append("\nParse errors:")
        for err in report["parse_errors"]:
            lines.append(f"  - {err}")
    if report["duplicate_ids"]:
        lines.append("\nDuplicate IDs:")
        for item in report["duplicate_ids"]:
            lines.append(f"  - {item['id']}: {', '.join(item['paths'])}")
    if report["invalid_schema"]:
        lines.append("\nInvalid frontmatter values:")
        for item in report["invalid_schema"]:
            lines.append(f"  - {item['path']}: {item['field']}={item['value']!r}")
    if report["broken_wikilinks"]:
        lines.append("\nBroken wikilinks:")
        for item in report["broken_wikilinks"]:
            lines.append(f"  - {item['source']} -> [[{item['target']}]]")
    if report["orphan_pages"]:
        lines.append("\nOrphan pages:")
        for item in report["orphan_pages"]:
            lines.append(f"  - {item['id']} ({item['title']}) [{item['path']}]")
    if report["alias_collisions"]:
        lines.append("\nAlias collisions:")
        for item in report["alias_collisions"]:
            owners = ", ".join(f"{p['title']}({p['id']})" for p in item["pages"])
            lines.append(f"  - {item['alias']}: {owners}")
    if report["broken_relative_links"]:
        lines.append("\nBroken relative Markdown links:")
        for item in report["broken_relative_links"]:
            lines.append(f"  - {item['source']} -> {item['target']}")
    if report["encoding_errors"]:
        lines.append("\nEncoding errors:")
        for item in report["encoding_errors"]:
            lines.append(f"  - {item['path']}: {item['error']}")
    if report["export_stale"]:
        lines.append("\nStale exports (run `python3 tools/novel.py export`):")
        for key, rel in report["export_stale"].items():
            lines.append(f"  - {key}: {rel}")
    if report["export_error"]:
        lines.append(f"\nExport error: {report['export_error']}")
    return "\n".join(lines)
