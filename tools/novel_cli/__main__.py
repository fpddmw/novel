from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from . import check, compile as compile_mod, config, export, refs, search


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="novel",
        description="Unified lightweight CLI for 《西幻史诗》 Wiki-first workspace.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # check
    p_check = sub.add_parser("check", help="Validate Wiki links, aliases, schema, relative links, encoding, and exports.")
    p_check.add_argument("--export", action="store_true", help="Also fail if 设定集/ exports are stale.")
    p_check.add_argument("--json", action="store_true", help="Print JSON output.")

    # search
    p_search = sub.add_parser("search", help="Search Wiki and active outlines with optional link expansion.")
    p_search.add_argument("query", help="Search keywords (space/comma separated).")
    p_search.add_argument("--kind", help="Filter by kind (e.g., character, mechanism, location).")
    p_search.add_argument("--status", help="Filter by status (e.g., stable, planned).")
    p_search.add_argument("--top-k", type=int, default=10, help="Maximum primary matches (default: 10).")
    p_search.add_argument("--hops", type=int, default=0, help="Expand linked Wiki pages up to N hops (default: 0).")
    p_search.add_argument("--include-meta", action="store_true", help="Include wiki/meta/ preference docs.")
    p_search.add_argument("--json", action="store_true", help="Print JSON output.")

    # pack
    p_pack = sub.add_parser("pack", help="Assemble a tiered temporary context packet.")
    p_pack.add_argument("query", help="Scene, plot, or character query.")
    p_pack.add_argument("--mode", choices=("prose", "plot", "external"), default="prose", help="Target workflow mode.")
    p_pack.add_argument("--top-k", type=int, default=8, help="Primary hit limit (default: 8).")
    p_pack.add_argument("--hops", type=int, default=1, help="Linked Wiki expansion hops (default: 1).")
    p_pack.add_argument("--out", help="Write packet to file instead of stdout.")

    # export
    p_export = sub.add_parser("export", help="Generate or check 设定集/01~04.md reading views from wiki/.")
    p_export.add_argument("--check", action="store_true", help="Check freshness without writing files (exit 1 if stale).")

    # refs
    p_refs = sub.add_parser("refs", help="Inspect incoming references, safely rename Wiki IDs, or touch metadata.")
    refs_sub = p_refs.add_subparsers(dest="refs_action")
    p_refs.add_argument("target", nargs="?", help="Wiki ID or keyword to locate references for.")
    p_refs.add_argument("--json", action="store_true", help="Print JSON output.")

    p_rename = refs_sub.add_parser("rename-id", help="Safely rename a Wiki ID across all active files.")
    p_rename.add_argument("old_id", help="Existing Wiki ID.")
    p_rename.add_argument("new_id", help="New Wiki ID.")
    p_rename.add_argument("--dry-run", action="store_true", help="Preview affected files without modifying them.")

    p_touch = refs_sub.add_parser("touch", help="Update frontmatter `updated` date and sync `links` from body.")
    p_touch.add_argument("paths", nargs="+", help="Wiki file paths to update.")
    p_touch.add_argument("--date", help="Override YYYY-MM-DD stamp.")
    p_touch.add_argument("--no-sync-links", action="store_true", help="Only update `updated` without touching `links`.")

    # compile
    p_compile = sub.add_parser("compile", help="Compile volume manuscript chapters and print word counts.")
    p_compile.add_argument("--volume", type=int, default=1, help="Volume number (default: 1).")
    p_compile.add_argument("--source", help="Custom chapter directory.")
    p_compile.add_argument("--out-dir", help="Custom output directory (default: .cache/manuscript).")
    p_compile.add_argument("--no-write", action="store_true", help="Only print stats without writing compiled file.")
    p_compile.add_argument("--json", action="store_true", help="Print JSON output.")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    # Handle `novel refs <id>` vs `novel refs rename-id ...` / `novel refs touch ...`
    raw_args = list(argv) if argv is not None else None
    if raw_args is not None:
        args = parser.parse_args(raw_args)
    else:
        import sys
        argv_list = sys.argv[1:]
        if len(argv_list) >= 2 and argv_list[0] == "refs" and argv_list[1] not in {"rename-id", "touch", "-h", "--help"}:
            # Parse target lookup cleanly without subparser collision
            p_lookup = argparse.ArgumentParser(prog="novel refs")
            p_lookup.add_argument("target")
            p_lookup.add_argument("--json", action="store_true")
            ns = p_lookup.parse_args(argv_list[1:])
            res = refs.find_refs(ns.target)
            if ns.json:
                print(json.dumps(res, ensure_ascii=False, indent=2))
            else:
                print(f"References for `{res['target']}` (source: {res['resolved_path'] or 'not a wiki id'}):")
                print(f"- Frontmatter links ({len(res['frontmatter_links'])}): {', '.join(res['frontmatter_links']) or 'none'}")
                print(f"- Body wikilinks ({len(res['wikilinks'])}):")
                for hit in res["wikilinks"]:
                    print(f"  - {hit['path']}:{hit['line']}: {hit['text']}")
                print(f"- Text mentions ({res['total_mentions']} total, showing up to 60):")
                for hit in res["mentions"][:25]:
                    print(f"  - {hit['path']}:{hit['line']}: {hit['text']}")
            return 0
        args = parser.parse_args(argv_list)

    if args.command == "check":
        report = check.check_workspace(check_export=args.export)
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            print(check.format_report(report))
        return 0 if report["ok"] else 1

    if args.command == "search":
        payload = search.search_docs(
            args.query,
            kind=args.kind,
            status=args.status,
            top_k=args.top_k,
            hops=args.hops,
            include_meta=args.include_meta,
        )
        if args.json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print(search.format_search_text(payload))
        return 0

    if args.command == "pack":
        markdown = search.build_context_pack(
            args.query,
            mode=args.mode,
            top_k=args.top_k,
            hops=args.hops,
        )
        if args.out:
            out_path = Path(args.out)
            if not out_path.is_absolute():
                out_path = config.ROOT / out_path
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(markdown, encoding="utf-8")
            print(f"Written context pack -> {out_path}")
        else:
            print(markdown)
        return 0

    if args.command == "export":
        res = export.export_all(check=args.check)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 1 if res["stale"] else 0

    if args.command == "refs":
        if args.refs_action == "rename-id":
            res = refs.rename_id(args.old_id, args.new_id, dry_run=args.dry_run)
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0
        if args.refs_action == "touch":
            res = refs.touch_pages(args.paths, today=args.date, sync_links=not args.no_sync_links)
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0
        if args.target:
            res = refs.find_refs(args.target)
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0
        parser.parse_args(["refs", "--help"])
        return 2

    if args.command == "compile":
        res = compile_mod.compile_volume(
            volume=args.volume,
            source_dir=Path(args.source) if args.source else None,
            out_dir=Path(args.out_dir) if args.out_dir else None,
            write_files=not args.no_write,
        )
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(f"Volume {res['volume']} ({res['source_dir']}): {res['chapter_count']} chapters, {res['total_chars']} chars")
            for ch in res["chapters"]:
                print(f"  - Ch {ch['chapter']:02d} {ch['title']}: {ch['chars']} chars ({ch['path']})")
            if res["outputs"]:
                print(f"Outputs: {res['outputs']}")
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
