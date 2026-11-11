from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_GLOBS = ["第一卷/正文/*.md", "第一卷/细纲/*.md", "第二卷/*.md"]
REPORT_MD = ROOT / "novel_assistant/reports/style_lint/last_style_lint.md"
REPORT_JSON = ROOT / "novel_assistant/reports/style_lint/last_style_lint.json"


RULES: list[dict[str, Any]] = [
    {"id": "banned_deep_breath", "category": "banned_phrase", "severity": "P2", "pattern": r"深吸了?一口气", "message": "禁用句柄：深吸一口气。"},
    {"id": "banned_weather_flat", "category": "banned_phrase", "severity": "P2", "pattern": r"平静得像是在谈论天气|声音很平", "message": "禁用翻译腔式平静描写。"},
    {"id": "banned_micro_frown", "category": "banned_phrase", "severity": "P2", "pattern": r"眉头不可察觉地皱", "message": "禁用句柄：眉头不可察觉地皱。"},
    {"id": "banned_shrug", "category": "banned_phrase", "severity": "P3", "pattern": r"耸了耸肩", "message": "禁用滥俗动作：耸肩。"},
    {"id": "banned_not_but", "category": "mechanical_rhetoric", "severity": "P2", "pattern": r"不是[^。！？\n]{0,40}不是[^。！？\n]{0,60}而是", "message": "机械排比：不是……不是……而是……。"},
    {"id": "banned_no_only", "category": "mechanical_rhetoric", "severity": "P2", "pattern": r"没有[^。！？\n]{0,60}只有", "message": "机械排比：没有……只有……。"},
    {"id": "numbered_analysis", "category": "analysis_intrusion", "severity": "P1", "pattern": r"第一种可能|第二种可能|第三种可能|首先[^。！？\n]{0,30}其次|一方面[^。！？\n]{0,50}另一方面", "message": "分析文体可能入侵叙事。"},
    {"id": "file_cabinet_mind", "category": "analysis_intrusion", "severity": "P2", "pattern": r"脑子里[^。！？\n]{0,40}(格子|标签|文件夹|档案|归类|整理)", "message": "脑内档案柜式描写风险。"},
    {"id": "direct_emotion_label", "category": "emotion_telling", "severity": "P2", "pattern": r"(十分|非常|很|极其)?(愤怒|悲伤|恐惧|害怕|震惊|绝望|痛苦)", "message": "直接情绪标签，考虑用动作或感官承载。"},
    {"id": "summary_phrase", "category": "explanatory_summary", "severity": "P2", "pattern": r"总而言之|换句话说|这说明|原因很简单|这意味着|这就是", "message": "解释性总结风险。"},
    {"id": "symbol_explained", "category": "explanatory_summary", "severity": "P3", "pattern": r"象征着|意味着某种|代表着", "message": "意象解释风险，考虑让意象停在场景里。"},
    {"id": "timed_pause", "category": "pause_overuse", "severity": "P3", "pattern": r"停了[一二两三四五六七八九十0-9]+(秒|息)|停了一拍|沉默了[一二两三四五六七八九十0-9]+(秒|息)", "message": "计时器式停顿，注意每节上限。"},
    {"id": "montage_then", "category": "vision_montage", "severity": "P2", "pattern": r"然后是[^。！？\n]{0,40}然后是", "message": "幻视/蒙太奇不宜用然后是串帧。"}
]


def iter_files(inputs: list[str]) -> list[Path]:
    if inputs:
        files = []
        for item in inputs:
            path = ROOT / item
            if path.is_file():
                files.append(path)
            elif path.is_dir():
                files.extend(sorted(path.rglob("*.md")))
        return sorted(set(files))
    found: list[Path] = []
    for pattern in DEFAULT_GLOBS:
        found.extend(ROOT.glob(pattern))
    return sorted(set(found))


def lint_file(path: Path) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    text = path.read_text(encoding="utf-8-sig")
    for line_no, line in enumerate(text.splitlines(), start=1):
        for rule in RULES:
            if re.search(rule["pattern"], line):
                findings.append(
                    {
                        "path": path.relative_to(ROOT).as_posix(),
                        "line": line_no,
                        "rule_id": rule["id"],
                        "category": rule["category"],
                        "severity": rule["severity"],
                        "message": rule["message"],
                        "snippet": line.strip()[:180]
                    }
                )
    return findings


def render(findings: list[dict[str, Any]], files: list[Path]) -> str:
    lines: list[str] = []
    lines.append("# Narrative Execution Sentence Scanner Report")
    lines.append("")
    lines.append(f"- Generated: {datetime.now().isoformat(timespec='seconds')}")
    lines.append(f"- Files scanned: {len(files)}")
    lines.append(f"- Findings: {len(findings)}")
    lines.append("")
    lines.append("This report only marks sentence-level surface risks for narrative execution review. It does not diagnose full scene function and does not edit manuscript files.")
    lines.append("")
    if not findings:
        lines.append("No findings.")
        return "\n".join(lines) + "\n"
    lines.append("Surface signals:")
    lines.append("")
    for item in sorted(findings, key=lambda x: (x["severity"], x["path"], x["line"])):
        lines.append(f"- {item['severity']} `{item['path']}:{item['line']}` {item['message']}")
        lines.append(f"  Snippet: {item['snippet']}")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan manuscript text for sentence-level narrative execution risks without modifying files.")
    parser.add_argument("paths", nargs="*", help="Optional files or directories. Defaults to 第一卷/正文, 第一卷/细纲 and 第二卷 markdown files")
    parser.add_argument("--json", default=str(REPORT_JSON), help="JSON report path")
    parser.add_argument("--json-output", dest="json", default=str(REPORT_JSON), help="Alias for --json.")
    parser.add_argument("--markdown", default=str(REPORT_MD), help="Markdown report path")
    parser.add_argument("--output", dest="markdown", default=str(REPORT_MD), help="Alias for --markdown.")
    parser.add_argument("--print-json", action="store_true", help="Print JSON report to stdout.")
    parser.add_argument("--no-write", action="store_true", help="Print the Markdown report instead of writing output files.")
    parser.add_argument("--force-rebuild", action="store_true", help="Accepted for report-interface consistency; this scanner does not use derived caches.")
    args = parser.parse_args()
    files = iter_files(args.paths)
    findings: list[dict[str, Any]] = []
    for path in files:
        findings.extend(lint_file(path))

    md_path = Path(args.markdown)
    json_path = Path(args.json)
    if not md_path.is_absolute():
        md_path = ROOT / md_path
    if not json_path.is_absolute():
        json_path = ROOT / json_path
    report = {"generated": datetime.now().isoformat(timespec="seconds"), "findings": findings}
    markdown = render(findings, files)
    if args.print_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    elif args.no_write:
        print(markdown)
    else:
        md_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.parent.mkdir(parents=True, exist_ok=True)
        md_path.write_text(markdown, encoding="utf-8-sig")
        json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8-sig")
        print(f"narrative execution sentence scan -> {md_path} ({len(findings)} findings)")


if __name__ == "__main__":
    main()
