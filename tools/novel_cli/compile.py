from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

from . import config


def chapter_number(path: Path) -> int:
    match = re.match(r"(\d+)_", path.name)
    return int(match.group(1)) if match else 999


def visible_chars(text: str) -> int:
    stripped = re.sub(r"\A---\r?\n.*?\r?\n---\r?\n?", "", text, flags=re.DOTALL)
    stripped = re.sub(r"```.*?```", "", stripped, flags=re.DOTALL)
    stripped = re.sub(r"^#+\s*", "", stripped, flags=re.MULTILINE)
    stripped = re.sub(r"\s+", "", stripped)
    return len(stripped)


def compile_volume(
    *,
    volume: int = 1,
    source_dir: Path | None = None,
    out_dir: Path | None = None,
    root: Path = config.ROOT,
    write_files: bool = True,
) -> dict[str, Any]:
    rel_src = config.VOLUME_MANUSCRIPT_DIRS.get(volume, f"第{volume}卷/正文")
    src = source_dir or (root / rel_src)
    if not src.is_absolute():
        src = root / src
    dest = out_dir or (root / ".cache" / "manuscript")
    if not dest.is_absolute():
        dest = root / dest

    chapter_files = sorted(src.glob("[0-9][0-9]_*.md"), key=chapter_number) if src.exists() else []
    compiled_lines = [
        f"# 第{volume}卷合订稿",
        "",
        f"> Generated: {datetime.now().isoformat(timespec='seconds')}",
        "",
        "## 目录",
        "",
    ]
    chapters: list[dict[str, Any]] = []
    for path in chapter_files:
        compiled_lines.append(f"- {path.stem}")
    compiled_lines.append("")

    for path in chapter_files:
        text = path.read_text(encoding="utf-8-sig").strip()
        stat = path.stat()
        chars = visible_chars(text)
        chapters.append({
            "chapter": chapter_number(path),
            "title": path.stem,
            "path": path.resolve().relative_to(root.resolve()).as_posix(),
            "chars": chars,
            "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds"),
        })
        compiled_lines.extend(["", "---", "", text, ""])

    total_chars = sum(c["chars"] for c in chapters)
    result: dict[str, Any] = {
        "volume": volume,
        "source_dir": src.resolve().relative_to(root.resolve()).as_posix() if src.exists() else rel_src,
        "chapter_count": len(chapters),
        "total_chars": total_chars,
        "chapters": chapters,
        "outputs": {},
    }

    if write_files and chapters:
        dest.mkdir(parents=True, exist_ok=True)
        compiled_path = dest / f"volume_{volume:02d}_compiled.md"
        stats_path = dest / f"volume_{volume:02d}_stats.json"
        compiled_path.write_text("\n".join(compiled_lines).rstrip() + "\n", encoding="utf-8")
        stats_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        result["outputs"] = {
            "compiled": compiled_path.resolve().relative_to(root.resolve()).as_posix(),
            "stats": stats_path.resolve().relative_to(root.resolve()).as_posix(),
        }

    return result
