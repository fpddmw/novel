from __future__ import annotations

import hashlib
import json
import argparse
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable


ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = Path(__file__).with_name("config.json")
MECHANISM_VERSION = "tool_mechanism_2026_06_03"
REPORT_INTERFACE_VERSION = "0.2"
DEFAULT_SOURCE_SUFFIXES = {".md", ".json", ".yaml", ".yml"}
STRONG_STATUSES = {"stable", "current_draft"}
PLANNING_STATUSES = {"planned", "outline_draft"}
PLANNING_SOURCE_TYPES = {
    "chapter_plan",
    "volume_outline",
    "plot_plan",
    "outline",
    "planning_material",
}
SOURCE_STATUS_OVERRIDE_POLICIES = {"allow_override", "allow_stronger_records"}
REPORT_OUTPUT_HELP = "Markdown report output path."
REPORT_JSON_OUTPUT_HELP = "JSON report output path."


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8-sig")


def normalize_path(value: str) -> str:
    return value.replace("\\", "/").strip("/")


def rel(path: Path) -> str:
    return path.resolve().relative_to(ROOT.resolve()).as_posix()


def display_path(path: Path | None) -> str:
    if path is None:
        return ""
    resolved = path.resolve()
    if is_relative_to(resolved, ROOT):
        return rel(resolved)
    return str(path)


def is_relative_to(path: Path, base: Path) -> bool:
    try:
        path.resolve().relative_to(base.resolve())
        return True
    except ValueError:
        return False


def ensure_under(path: Path, base: Path, label: str) -> Path:
    resolved = path.resolve()
    if not is_relative_to(resolved, base):
        raise ValueError(f"{label} must stay under {base.relative_to(ROOT).as_posix()}")
    return path


def config_path(value: str) -> Path:
    path = Path(normalize_path(value))
    return path if path.is_absolute() else ROOT / path


def resolve_output_path(path_value: str | None, default: str | Path | None = None) -> Path | None:
    value = path_value if path_value not in {None, ""} else default
    if value in {None, ""}:
        return None
    path = Path(str(value))
    return path if path.is_absolute() else ROOT / normalize_path(str(value))


def add_common_report_args(
    parser: argparse.ArgumentParser,
    *,
    markdown_default: str | Path | None = None,
    json_default: str | Path | None = None,
    output_dest: str = "output",
    json_dest: str = "json_output",
    include_markdown: bool = True,
    include_json_output: bool = True,
    include_no_write: bool = True,
    include_force_rebuild: bool = True,
) -> None:
    if include_markdown:
        parser.add_argument("--output", dest=output_dest, default=markdown_default, help=REPORT_OUTPUT_HELP)
        parser.add_argument("--markdown", dest=output_dest, default=markdown_default, help="Alias for --output.")
    if include_json_output:
        parser.add_argument("--json-output", dest=json_dest, default=json_default, help=REPORT_JSON_OUTPUT_HELP)
    if include_no_write:
        parser.add_argument("--no-write", action="store_true", help="Print the report instead of writing output files.")
    if include_force_rebuild:
        parser.add_argument("--force-rebuild", action="store_true", help="Rebuild derived caches before producing the report.")


def write_text_if_allowed(path: Path | None, text: str, *, no_write: bool = False) -> None:
    if no_write or path is None:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8-sig")


def write_json_if_allowed(path: Path | None, value: Any, *, no_write: bool = False) -> None:
    if no_write or path is None:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8-sig")


def is_excluded(path: Path, config: dict[str, Any]) -> bool:
    relative = rel(path)
    for item in config.get("exclude_roots", []):
        prefix = normalize_path(str(item))
        if relative == prefix or relative.startswith(prefix + "/"):
            return True
    return False


def iter_config_source_files(
    config: dict[str, Any],
    *,
    suffixes: set[str] | None = None,
) -> list[Path]:
    suffixes = suffixes or DEFAULT_SOURCE_SUFFIXES
    files: list[Path] = []
    seen: set[Path] = set()
    for item in config.get("source_roots", []):
        root = config_path(str(item))
        if root.is_file():
            candidates = [root]
        elif root.is_dir():
            candidates = [p for p in root.rglob("*") if p.is_file()]
        else:
            continue
        for path in candidates:
            if path.suffix.lower() not in suffixes:
                continue
            if is_excluded(path, config):
                continue
            resolved = path.resolve()
            if resolved not in seen:
                seen.add(resolved)
                files.append(path)
    return sorted(files, key=rel)


def iter_files_under(root: Path, suffixes: set[str]) -> list[Path]:
    if not root.exists():
        return []
    return sorted(
        (path for path in root.rglob("*") if path.is_file() and path.suffix.lower() in suffixes),
        key=rel,
    )


def iter_tool_files() -> list[Path]:
    root = ROOT / "novel_assistant/tools"
    return iter_files_under(root, {".py", ".json"})


def file_digest(path: Path) -> str:
    digest = hashlib.sha1()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def source_fingerprint(paths: Iterable[Path]) -> dict[str, Any]:
    items: list[dict[str, Any]] = []
    aggregate = hashlib.sha1()
    latest_mtime = 0.0
    for path in sorted((p.resolve() for p in paths), key=lambda p: p.as_posix()):
        if not path.exists() or not path.is_file():
            continue
        stat = path.stat()
        relative = rel(path)
        digest = file_digest(path)
        latest_mtime = max(latest_mtime, stat.st_mtime)
        items.append(
            {
                "path": relative,
                "size": stat.st_size,
                "mtime_ns": stat.st_mtime_ns,
                "sha1": digest,
            }
        )
        aggregate.update(relative.encode("utf-8"))
        aggregate.update(b"\0")
        aggregate.update(digest.encode("ascii"))
        aggregate.update(b"\0")
    return {
        "schema_version": "0.1",
        "count": len(items),
        "latest_mtime": datetime.fromtimestamp(latest_mtime).isoformat(timespec="seconds") if items else None,
        "digest": aggregate.hexdigest(),
        "items": items,
    }


def fingerprint_matches(left: dict[str, Any] | None, right: dict[str, Any] | None) -> bool:
    if not isinstance(left, dict) or not isinstance(right, dict):
        return False
    return left.get("digest") == right.get("digest") and left.get("count") == right.get("count")


def tool_fingerprint(paths: Iterable[Path] | None = None) -> dict[str, Any]:
    return source_fingerprint(paths or iter_tool_files())


def cache_is_fresh(
    cache: dict[str, Any] | None,
    source_paths: Iterable[Path],
    *,
    tool_paths: Iterable[Path] | None = None,
) -> bool:
    if not isinstance(cache, dict):
        return False
    if not fingerprint_matches(cache.get("source_fingerprint"), source_fingerprint(source_paths)):
        return False
    if tool_paths is not None and not fingerprint_matches(cache.get("tool_fingerprint"), tool_fingerprint(tool_paths)):
        return False
    return True


def meta_path(primary_output: Path) -> Path:
    return primary_output.with_name(primary_output.name + ".meta.json")


def write_cache_meta(
    primary_output: Path,
    *,
    source_paths: Iterable[Path],
    tool_paths: Iterable[Path] | None = None,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    meta = {
        "schema_version": "0.1",
        "built_at": datetime.now().isoformat(timespec="seconds"),
        "primary_output": rel(primary_output),
        "source_fingerprint": source_fingerprint(source_paths),
    }
    if tool_paths is not None:
        meta["tool_fingerprint"] = tool_fingerprint(tool_paths)
    if extra:
        meta.update(extra)
    write_json(meta_path(primary_output), meta)
    return meta


def read_cache_meta(primary_output: Path) -> dict[str, Any] | None:
    path = meta_path(primary_output)
    if not path.exists():
        return None
    return load_json(path)


def cache_meta_is_fresh(
    primary_output: Path,
    source_paths: Iterable[Path],
    *,
    tool_paths: Iterable[Path] | None = None,
) -> bool:
    if not primary_output.exists():
        return False
    meta = read_cache_meta(primary_output)
    if not meta:
        return False
    return cache_is_fresh(meta, source_paths, tool_paths=tool_paths)


def source_is_planning_material(source_meta: dict[str, Any] | None) -> bool:
    if not isinstance(source_meta, dict):
        return False
    return (
        source_meta.get("canon_status") in PLANNING_STATUSES
        or source_meta.get("canon_layer") == "plot_planning"
        or source_meta.get("type") in PLANNING_SOURCE_TYPES
    )


def cap_status_by_source(status: str, source_meta: dict[str, Any] | None) -> str:
    if not source_is_planning_material(source_meta):
        return status
    if source_meta.get("record_status_policy") in SOURCE_STATUS_OVERRIDE_POLICIES:
        return status
    if status in STRONG_STATUSES:
        source_status = source_meta.get("canon_status")
        return source_status if source_status in PLANNING_STATUSES else "planned"
    return status


def layer_for_capped_status(canon_layer: str, status: str) -> str:
    if status in PLANNING_STATUSES:
        return "plot_planning"
    return canon_layer
