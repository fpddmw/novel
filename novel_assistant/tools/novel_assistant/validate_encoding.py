from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import tool_utils


ROOT = tool_utils.ROOT
CONFIG_PATH = tool_utils.CONFIG_PATH
DEFAULT_MARKDOWN = "novel_assistant/reports/validation/encoding_health.md"
DEFAULT_JSON = "novel_assistant/reports/validation/encoding_health.json"
TEXT_SUFFIXES = {".md", ".json", ".jsonl", ".yaml", ".yml", ".py", ".txt"}


def add_issue(
    issues: list[dict[str, Any]],
    *,
    severity: str,
    kind: str,
    message: str,
    path: str = "",
    evidence: str = "",
) -> None:
    issues.append(
        {
            "severity": severity,
            "kind": kind,
            "message": message,
            "path": path,
            "evidence": evidence,
        }
    )


def candidate_files(config: dict[str, Any], *, include_tools: bool = True) -> list[Path]:
    files = list(tool_utils.iter_config_source_files(config, suffixes=TEXT_SUFFIXES))
    if include_tools:
        tools_root = ROOT / "novel_assistant/tools"
        files.extend(path for path in tools_root.rglob("*") if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES)
    seen: set[Path] = set()
    result: list[Path] = []
    for path in files:
        resolved = path.resolve()
        if resolved in seen:
            continue
        seen.add(resolved)
        result.append(path)
    return sorted(result, key=tool_utils.rel)


def validate_file(path: Path, issues: list[dict[str, Any]]) -> dict[str, Any]:
    rel_path = tool_utils.rel(path)
    try:
        data = path.read_bytes()
    except OSError as error:
        add_issue(issues, severity="high", kind="file_read_error", message=str(error), path=rel_path)
        return {"path": rel_path, "bytes": 0, "decoded": False}
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        add_issue(
            issues,
            severity="high",
            kind="utf8_decode_error",
            message="File cannot be decoded as UTF-8.",
            path=rel_path,
            evidence=str(error),
        )
        return {"path": rel_path, "bytes": len(data), "decoded": False}
    if "\ufffd" in text:
        add_issue(
            issues,
            severity="medium",
            kind="replacement_character_present",
            message="Decoded text contains U+FFFD replacement characters.",
            path=rel_path,
        )
    suspicious_controls = [
        f"U+{ord(char):04X}"
        for char in text
        if ord(char) < 32 and char not in "\r\n\t"
    ]
    if suspicious_controls:
        add_issue(
            issues,
            severity="medium",
            kind="unexpected_control_character",
            message="Decoded text contains unexpected control characters.",
            path=rel_path,
            evidence=", ".join(sorted(set(suspicious_controls))[:8]),
        )
    return {"path": rel_path, "bytes": len(data), "chars": len(text), "decoded": True}


def validate(*, include_tools: bool = True) -> dict[str, Any]:
    config = tool_utils.load_json(CONFIG_PATH)
    issues: list[dict[str, Any]] = []
    files = candidate_files(config, include_tools=include_tools)
    file_stats = [validate_file(path, issues) for path in files]
    stdout_encoding = (sys.stdout.encoding or "").lower()
    if stdout_encoding and "utf" not in stdout_encoding:
        add_issue(
            issues,
            severity="low",
            kind="terminal_encoding_warning",
            message="Terminal encoding is not UTF-oriented; terminal display may look corrupt even when files are valid UTF-8.",
            evidence=stdout_encoding,
        )
    severity_order = {"high": 0, "medium": 1, "low": 2}
    issues.sort(key=lambda item: (severity_order.get(item["severity"], 9), item["kind"], item.get("path", "")))
    decoded_count = sum(1 for item in file_stats if item.get("decoded"))
    return {
        "schema_version": "0.1",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "mechanism_version": tool_utils.MECHANISM_VERSION,
        "ok": not any(item["severity"] in {"high", "medium"} for item in issues),
        "issues": issues,
        "stats": {
            "files_checked": len(file_stats),
            "files_decoded": decoded_count,
            "include_tools": include_tools,
            "stdout_encoding": sys.stdout.encoding,
        },
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Encoding Health Report",
        "",
        f"- Generated: {report['generated_at']}",
        f"- Mechanism version: `{report['mechanism_version']}`",
        f"- OK: {report['ok']}",
        f"- Files checked: {report['stats']['files_checked']}",
        f"- Stdout encoding: {report['stats']['stdout_encoding']}",
        "",
    ]
    if not report["issues"]:
        lines.append("No encoding issues found. If a terminal shows mojibake, treat it as a display setting issue first.")
    else:
        for issue in report["issues"]:
            lines.append(f"- [{issue['severity']}] `{issue['kind']}` {issue['message']}")
            if issue.get("path"):
                lines.append(f"  Path: `{issue['path']}`")
            if issue.get("evidence"):
                lines.append(f"  Evidence: {issue['evidence']}")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate UTF-8 readability and terminal-display risk for project text files.")
    tool_utils.add_common_report_args(
        parser,
        markdown_default=DEFAULT_MARKDOWN,
        json_default=DEFAULT_JSON,
        include_force_rebuild=False,
    )
    parser.add_argument("--json", action="store_true", help="Print JSON to stdout.")
    parser.add_argument("--sources-only", action="store_true", help="Skip tool files and inspect configured source files only.")
    args = parser.parse_args()

    report = validate(include_tools=not args.sources_only)
    markdown = render_markdown(report)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    elif args.no_write:
        print(markdown)
    else:
        print(f"encoding health -> {tool_utils.resolve_output_path(args.output, DEFAULT_MARKDOWN)}")

    tool_utils.write_text_if_allowed(tool_utils.resolve_output_path(args.output, DEFAULT_MARKDOWN), markdown, no_write=args.no_write)
    tool_utils.write_json_if_allowed(tool_utils.resolve_output_path(args.json_output, DEFAULT_JSON), report, no_write=args.no_write)
    raise SystemExit(0 if report["ok"] else 1)


if __name__ == "__main__":
    main()
