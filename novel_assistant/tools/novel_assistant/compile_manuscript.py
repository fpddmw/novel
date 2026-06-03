from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_SOURCE = ROOT / "第一卷/正文"
OUTPUT_DIR = ROOT / "novel_assistant/reports/manuscript"


def chapter_number(path: Path) -> int:
    match = re.match(r"(\d+)_", path.name)
    return int(match.group(1)) if match else 999


def visible_count(text: str) -> int:
    stripped = re.sub(r"```.*?```", "", text, flags=re.S)
    stripped = re.sub(r"^#+\s*", "", stripped, flags=re.M)
    stripped = re.sub(r"\s+", "", stripped)
    return len(stripped)


def chapter_status(text: str) -> str:
    count = visible_count(text)
    if count < 250:
        return "placeholder"
    if "当前导入自 Word 文档" in text or "细纲" in text:
        return "outline_draft"
    return "draft"


def compile_volume(source_dir: Path, output_dir: Path) -> tuple[Path, Path, Path]:
    chapter_files = sorted(source_dir.glob("[0-9][0-9]_*.md"), key=chapter_number)
    compiled_lines: list[str] = []
    stats: list[dict[str, Any]] = []
    compiled_lines.append("# 第一卷合订稿")
    compiled_lines.append("")
    compiled_lines.append(f"> Generated: {datetime.now().isoformat(timespec='seconds')}")
    compiled_lines.append("")
    compiled_lines.append("## 目录")
    compiled_lines.append("")
    for path in chapter_files:
        title = path.stem
        compiled_lines.append(f"- {title}")
    compiled_lines.append("")
    for path in chapter_files:
        text = path.read_text(encoding="utf-8-sig").strip()
        stat = path.stat()
        stats.append(
            {
                "chapter": chapter_number(path),
                "path": path.relative_to(ROOT).as_posix(),
                "title": path.stem,
                "status": chapter_status(text),
                "chars_no_whitespace": visible_count(text),
                "bytes": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds")
            }
        )
        compiled_lines.append("")
        compiled_lines.append("---")
        compiled_lines.append("")
        compiled_lines.append(text)
        compiled_lines.append("")

    total_chars = sum(item["chars_no_whitespace"] for item in stats)
    recent = sorted(stats, key=lambda item: item["modified"], reverse=True)

    stats_lines: list[str] = []
    stats_lines.append("# 第一卷正文统计")
    stats_lines.append("")
    stats_lines.append(f"- Generated: {datetime.now().isoformat(timespec='seconds')}")
    stats_lines.append(f"- Chapters: {len(stats)}")
    stats_lines.append(f"- Total chars no whitespace: {total_chars}")
    stats_lines.append("")
    stats_lines.append("## Chapter Table")
    stats_lines.append("")
    stats_lines.append("| Chapter | File | Status | Chars | Modified |")
    stats_lines.append("|---:|---|---|---:|---|")
    for item in stats:
        stats_lines.append(
            f"| {item['chapter']} | `{item['path']}` | {item['status']} | "
            f"{item['chars_no_whitespace']} | {item['modified']} |"
        )
    stats_lines.append("")
    stats_lines.append("## Recently Modified")
    stats_lines.append("")
    for item in recent[:10]:
        stats_lines.append(f"- `{item['path']}` - {item['modified']} - {item['chars_no_whitespace']} chars")

    output_dir.mkdir(parents=True, exist_ok=True)
    compiled_path = output_dir / "volume_01_compiled.md"
    stats_md_path = output_dir / "volume_01_stats.md"
    stats_json_path = output_dir / "volume_01_stats.json"
    compiled_path.write_text("\n".join(compiled_lines) + "\n", encoding="utf-8-sig")
    stats_md_path.write_text("\n".join(stats_lines) + "\n", encoding="utf-8-sig")
    stats_json_path.write_text(
        json.dumps(
            {
                "generated": datetime.now().isoformat(timespec="seconds"),
                "total_chars_no_whitespace": total_chars,
                "chapters": stats
            },
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8-sig"
    )
    return compiled_path, stats_md_path, stats_json_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Compile manuscript chapters and generate non-invasive stats.")
    parser.add_argument("--source", default=str(DEFAULT_SOURCE), help="Chapter source directory")
    parser.add_argument("--output-dir", default=str(OUTPUT_DIR), help="Output report directory")
    args = parser.parse_args()
    source = Path(args.source)
    output = Path(args.output_dir)
    if not source.is_absolute():
        source = ROOT / source
    if not output.is_absolute():
        output = ROOT / output
    compiled, stats_md, stats_json = compile_volume(source, output)
    print(f"compiled manuscript -> {compiled}")
    print(f"stats -> {stats_md}")
    print(f"stats json -> {stats_json}")


if __name__ == "__main__":
    main()
