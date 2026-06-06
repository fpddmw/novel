from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import tool_utils


ROOT = tool_utils.ROOT
DEFAULT_MARKDOWN = "novel_assistant/reports/validation/tool_interfaces.md"
DEFAULT_JSON = "novel_assistant/reports/validation/tool_interfaces.json"

EXPECTED_FLAGS: dict[str, list[str]] = {
    "context_pack.py": ["--output", "--markdown", "--json-output", "--no-write", "--force-rebuild"],
    "continuity_candidates.py": ["--output", "--markdown", "--json-output", "--no-write", "--force-rebuild"],
    "detail_accountability.py": ["--output", "--markdown", "--json-output", "--no-write", "--force-rebuild"],
    "impact_analysis.py": ["--output", "--markdown", "--json-output", "--no-write", "--force-rebuild"],
    "manuscript_relation_candidates.py": ["--output", "--markdown", "--json-output", "--no-write", "--force-rebuild"],
    "story_graph_query.py": ["--output", "--markdown", "--json-output", "--no-write", "--force-rebuild"],
    "style_lint.py": ["--output", "--markdown", "--json-output", "--no-write", "--force-rebuild"],
    "vector_search.py": ["--output", "--markdown", "--json-output", "--no-write", "--force-rebuild"],
    "voice_audit.py": ["--output", "--markdown", "--json-output", "--no-write", "--force-rebuild"],
    "voice_lookup.py": ["--output", "--markdown", "--json-output", "--no-write", "--force-rebuild"],
    "wiki_maintenance.py": ["--output", "--markdown", "--json-output", "--no-write", "--force-rebuild"],
    "validate_encoding.py": ["--output", "--markdown", "--json-output", "--no-write"],
    "validate_source_status.py": ["--output", "--markdown", "--json-output", "--no-write", "--force-rebuild"],
}


def run_help(script: str) -> tuple[int, str]:
    completed = subprocess.run(
        [sys.executable, str(ROOT / "novel_assistant/tools/novel_assistant" / script), "--help"],
        cwd=ROOT,
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    return completed.returncode, completed.stdout


def validate() -> dict[str, Any]:
    tools: list[dict[str, Any]] = []
    issues: list[dict[str, Any]] = []
    for script, flags in EXPECTED_FLAGS.items():
        code, help_text = run_help(script)
        missing = [flag for flag in flags if flag not in help_text]
        tool = {
            "script": script,
            "returncode": code,
            "expected_flags": flags,
            "missing_flags": missing,
        }
        tools.append(tool)
        if code != 0:
            issues.append({"severity": "high", "script": script, "kind": "help_failed", "message": f"--help exited {code}"})
        for flag in missing:
            issues.append({"severity": "medium", "script": script, "kind": "missing_flag", "message": flag})
    return {
        "schema_version": "0.1",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "mechanism_version": tool_utils.MECHANISM_VERSION,
        "report_interface_version": tool_utils.REPORT_INTERFACE_VERSION,
        "ok": not any(item["severity"] in {"high", "medium"} for item in issues),
        "issues": issues,
        "tools": tools,
        "stats": {"tools_checked": len(tools), "issues": len(issues)},
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Tool Interface Validation",
        "",
        f"- Generated: {report['generated_at']}",
        f"- Mechanism version: `{report['mechanism_version']}`",
        f"- Interface version: `{report['report_interface_version']}`",
        f"- OK: {report['ok']}",
        "",
    ]
    if not report["issues"]:
        lines.append("All checked report/query tools expose the expected output and validation flags.")
    else:
        for issue in report["issues"]:
            lines.append(f"- [{issue['severity']}] `{issue['script']}` {issue['kind']}: {issue['message']}")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate common output-interface flags across report/query tools.")
    tool_utils.add_common_report_args(
        parser,
        markdown_default=DEFAULT_MARKDOWN,
        json_default=DEFAULT_JSON,
        include_force_rebuild=False,
    )
    parser.add_argument("--json", action="store_true", help="Print JSON to stdout.")
    args = parser.parse_args()
    report = validate()
    markdown = render_markdown(report)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    elif args.no_write:
        print(markdown)
    else:
        print(f"tool interface validation -> {tool_utils.resolve_output_path(args.output, DEFAULT_MARKDOWN)}")
    tool_utils.write_text_if_allowed(tool_utils.resolve_output_path(args.output, DEFAULT_MARKDOWN), markdown, no_write=args.no_write)
    tool_utils.write_json_if_allowed(tool_utils.resolve_output_path(args.json_output, DEFAULT_JSON), report, no_write=args.no_write)
    raise SystemExit(0 if report["ok"] else 1)


if __name__ == "__main__":
    main()
