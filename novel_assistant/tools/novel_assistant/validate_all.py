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
DEFAULT_MARKDOWN = "novel_assistant/reports/validation/validate_all.md"
DEFAULT_JSON = "novel_assistant/reports/validation/validate_all.json"
TOOL_DIR = ROOT / "novel_assistant/tools/novel_assistant"


def command_text(command: list[str]) -> str:
    return " ".join(command)


def run_step(name: str, command: list[str], *, parse_json: bool = False) -> dict[str, Any]:
    completed = subprocess.run(
        command,
        cwd=ROOT,
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    step: dict[str, Any] = {
        "name": name,
        "command": command_text(command),
        "returncode": completed.returncode,
        "ok": completed.returncode == 0,
        "stdout": completed.stdout,
    }
    if parse_json and completed.stdout.strip():
        try:
            step["json"] = json.loads(completed.stdout)
        except json.JSONDecodeError as error:
            step["ok"] = False
            step["json_error"] = str(error)
    return step


def mechanism_manifest() -> dict[str, Any]:
    path = TOOL_DIR / "mechanism_version.json"
    data = tool_utils.load_json(path)
    data["path"] = tool_utils.rel(path)
    return data


def build_steps(*, skip_tests: bool, skip_rebuild: bool, smoke: bool) -> list[tuple[str, list[str], bool]]:
    py = sys.executable
    steps: list[tuple[str, list[str], bool]] = []
    if not skip_tests:
        steps.append(("mechanism_tests", [py, "-m", "unittest", "discover", "-s", "novel_assistant/tools/tests", "-v"], False))
    if not skip_rebuild:
        steps.append(("rebuild_all", [py, str(TOOL_DIR / "rebuild_all.py")], False))
    steps.extend(
        [
            ("validate_isolation", [py, str(TOOL_DIR / "validate_isolation.py"), "--json"], True),
            ("validate_source_status", [py, str(TOOL_DIR / "validate_source_status.py"), "--json", "--no-write"], True),
            ("validate_tool_interfaces", [py, str(TOOL_DIR / "validate_tool_interfaces.py"), "--json", "--no-write"], True),
            ("validate_encoding", [py, str(TOOL_DIR / "validate_encoding.py"), "--json", "--no-write"], True),
        ]
    )
    if smoke:
        steps.extend(
            [
                (
                    "wiki_projection_export_pack_smoke",
                    [
                        py,
                        str(TOOL_DIR / "wiki_projection.py"),
                        "export-pack",
                        "铁匠铺 布莱克 尤利安 城市工坊来信",
                        "--type",
                        "external_ai",
                        "--top-k",
                        "3",
                        "--wiki-k",
                        "3",
                        "--canon-k",
                        "3",
                        "--output",
                        "novel_assistant/context_packs/generated/smoke_external_ai_pack.md",
                        "--json-output",
                        "novel_assistant/context_packs/generated/smoke_external_ai_pack.json",
                    ],
                    False,
                ),
                (
                    "context_pack_smoke",
                    [
                        py,
                        str(TOOL_DIR / "context_pack.py"),
                        "石桥镇 第一章 绝笔信",
                        "--mode",
                        "scene",
                        "--output",
                        "novel_assistant/reports/validation/smoke_context_pack.md",
                        "--json-output",
                        "novel_assistant/reports/validation/smoke_context_pack.json",
                    ],
                    False,
                ),
                (
                    "voice_audit_smoke",
                    [
                        py,
                        str(TOOL_DIR / "voice_audit.py"),
                        "尤利安说：我没事。",
                        "--text",
                        "--markdown",
                        "novel_assistant/reports/validation/smoke_voice_audit.md",
                        "--json-output",
                        "novel_assistant/reports/validation/smoke_voice_audit.json",
                    ],
                    False,
                ),
                (
                    "manuscript_candidates_smoke",
                    [
                        py,
                        str(TOOL_DIR / "manuscript_relation_candidates.py"),
                        "邮袋 衣袋 木箱",
                        "--limit",
                        "20",
                        "--output",
                        "novel_assistant/reports/validation/smoke_relation_candidates.md",
                        "--json-output",
                        "novel_assistant/reports/validation/smoke_relation_candidates.json",
                    ],
                    False,
                ),
            ]
        )
    return steps


def validate(*, skip_tests: bool = False, skip_rebuild: bool = False, smoke: bool = True) -> dict[str, Any]:
    manifest = mechanism_manifest()
    steps = [run_step(name, command, parse_json=parse_json) for name, command, parse_json in build_steps(skip_tests=skip_tests, skip_rebuild=skip_rebuild, smoke=smoke)]
    ok = all(step["ok"] for step in steps)
    return {
        "schema_version": "0.1",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "mechanism_version": tool_utils.MECHANISM_VERSION,
        "mechanism_manifest": manifest,
        "ok": ok,
        "steps": steps,
        "stats": {
            "steps": len(steps),
            "passed": sum(1 for step in steps if step["ok"]),
            "failed": sum(1 for step in steps if not step["ok"]),
        },
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Writing Assistant Tool Validation",
        "",
        f"- Generated: {report['generated_at']}",
        f"- Mechanism version: `{report['mechanism_version']}`",
        f"- Scope: `{report['mechanism_manifest'].get('scope')}`",
        f"- OK: {report['ok']}",
        f"- Steps: {report['stats']['passed']}/{report['stats']['steps']} passed",
        "",
        "## Boundary",
        "",
        report["mechanism_manifest"].get("boundary", ""),
        "",
        "## Steps",
        "",
    ]
    for step in report["steps"]:
        status = "PASS" if step["ok"] else "FAIL"
        lines.append(f"- {status} `{step['name']}`")
        lines.append(f"  Command: `{step['command']}`")
        if not step["ok"]:
            excerpt = step.get("stdout", "")[-1200:].strip()
            if excerpt:
                lines.append("  Output:")
                lines.append("  ```text")
                lines.append(excerpt)
                lines.append("  ```")
            if step.get("json_error"):
                lines.append(f"  JSON error: {step['json_error']}")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the full writing-assistant tool health gate.")
    tool_utils.add_common_report_args(
        parser,
        markdown_default=DEFAULT_MARKDOWN,
        json_default=DEFAULT_JSON,
        include_force_rebuild=False,
    )
    parser.add_argument("--json", action="store_true", help="Print JSON to stdout.")
    parser.add_argument("--skip-tests", action="store_true", help="Skip unittest discovery.")
    parser.add_argument("--skip-rebuild", action="store_true", help="Skip rebuild_all.py.")
    parser.add_argument("--no-smoke", action="store_true", help="Skip representative tool smoke runs.")
    args = parser.parse_args()

    report = validate(skip_tests=args.skip_tests, skip_rebuild=args.skip_rebuild, smoke=not args.no_smoke)
    markdown = render_markdown(report)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    elif args.no_write:
        print(markdown)
    else:
        print(f"validate all -> {tool_utils.resolve_output_path(args.output, DEFAULT_MARKDOWN)}")
    tool_utils.write_text_if_allowed(tool_utils.resolve_output_path(args.output, DEFAULT_MARKDOWN), markdown, no_write=args.no_write)
    tool_utils.write_json_if_allowed(tool_utils.resolve_output_path(args.json_output, DEFAULT_JSON), report, no_write=args.no_write)
    raise SystemExit(0 if report["ok"] else 1)


if __name__ == "__main__":
    main()
