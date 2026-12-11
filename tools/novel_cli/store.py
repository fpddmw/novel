from __future__ import annotations

import hashlib
import re
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from . import config

FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", re.DOTALL)
WIKILINK_RE = re.compile(r"\[\[([^\]|#\n]+)(?:#[^\]|\n]+)?(?:\|([^\]\n]+))?\]\]")
MARKDOWN_LINK_RE = re.compile(
    r"(?P<prefix>!?\[[^\]\n]*\]\()"
    r"(?P<target><[^>\n]+>|[^\s)\n]+)"
    r"(?P<suffix>(?:[ \t]+(?:\"[^\"\n]*\"|'[^'\n]*'|\([^ )\n]*\)))?\))"
)
CODE_SPAN_SPLIT_RE = re.compile(r"(`{3,}[\s\S]*?`{3,}|~{3,}[\s\S]*?~{3,}|`[^`\n]*`)")
CJK_RE = re.compile(r"[\u4e00-\u9fff]+")
WORD_RE = re.compile(r"[A-Za-z0-9_]+")


@dataclass
class WikiPage:
    id: str
    title: str
    kind: str
    status: str
    scope: str
    path: str
    abs_path: Path
    aliases: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    links: list[str] = field(default_factory=list)
    body_links: list[str] = field(default_factory=list)
    updated: str = ""
    raw_frontmatter: dict[str, Any] = field(default_factory=dict)
    body: str = ""

    @property
    def all_links(self) -> list[str]:
        seen: list[str] = []
        for item in self.links + self.body_links:
            if item not in seen:
                seen.append(item)
        return seen

    @property
    def summary(self) -> str:
        text = WIKILINK_RE.sub(lambda m: m.group(2) or m.group(1), self.body)
        lines = [line.strip() for line in text.splitlines() if line.strip() and not line.strip().startswith("#")]
        joined = re.sub(r"\s+", " ", " ".join(lines)).strip()
        return joined[:260] + ("…" if len(joined) > 260 else "")


@dataclass
class SearchDoc:
    doc_id: str
    title: str
    path: str
    kind: str
    status: str
    scope: str
    aliases: list[str]
    links: list[str]
    body: str


def strip_code(text: str) -> str:
    pieces = CODE_SPAN_SPLIT_RE.split(text)
    return "".join(piece if idx % 2 == 0 else " " for idx, piece in enumerate(pieces))


def parse_inline_list(raw: str) -> list[str]:
    text = raw.strip()
    if text.startswith("[") and text.endswith("]"):
        text = text[1:-1]
    items: list[str] = []
    cur: list[str] = []
    quote: str | None = None
    for ch in text:
        if quote:
            if ch == quote:
                quote = None
            else:
                cur.append(ch)
        else:
            if ch in ("'", '"'):
                quote = ch
            elif ch == ",":
                val = "".join(cur).strip()
                if val:
                    items.append(val)
                cur = []
            else:
                cur.append(ch)
    val = "".join(cur).strip()
    if val:
        items.append(val)
    return items


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}, text
    meta: dict[str, Any] = {}
    block = match.group(1)
    current_list_key: str | None = None
    for raw_line in block.splitlines():
        line = raw_line.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if current_list_key and re.match(r"^\s+-\s+", line):
            val = re.sub(r"^\s+-\s+", "", line).strip().strip("'\"")
            if val:
                meta.setdefault(current_list_key, []).append(val)
            continue
        current_list_key = None
        if ":" not in line:
            continue
        key, raw_val = line.split(":", 1)
        key = key.strip()
        val = raw_val.strip()
        if not val:
            meta[key] = []
            current_list_key = key
        elif val.startswith("[") and val.endswith("]"):
            meta[key] = parse_inline_list(val)
        else:
            meta[key] = val.strip("'\"")
    return meta, text[match.end():]


def extract_wikilinks(text: str) -> list[str]:
    clean = strip_code(text)
    seen: list[str] = []
    for match in WIKILINK_RE.finditer(clean):
        target = match.group(1).strip()
        if target and target not in seen:
            seen.append(target)
    return seen


def extract_markdown_links(text: str) -> list[str]:
    clean = strip_code(text)
    results: list[str] = []
    for match in MARKDOWN_LINK_RE.finditer(clean):
        target = match.group("target").strip("<>")
        results.append(target)
    return results


def rel_posix(path: Path, root: Path = config.ROOT) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def load_wiki_pages(root: Path = config.ROOT, wiki_root: Path | None = None) -> tuple[list[WikiPage], list[str]]:
    wroot = wiki_root or (root / "wiki")
    pages: list[WikiPage] = []
    errors: list[str] = []
    if not wroot.exists():
        return pages, [f"Wiki root not found: {wroot}"]
    for path in sorted(wroot.rglob("*.md")):
        try:
            text = path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError as exc:
            errors.append(f"UTF-8 decode error in {rel_posix(path, root)}: {exc}")
            continue
        meta, body = parse_frontmatter(text)
        rel = rel_posix(path, root)
        if not meta:
            errors.append(f"Missing YAML frontmatter in {rel}")
            continue
        wid = str(meta.get("id", "")).strip()
        title = str(meta.get("title", "")).strip()
        kind = str(meta.get("kind", "")).strip()
        status = str(meta.get("status", "")).strip()
        scope = str(meta.get("scope", "")).strip()
        if not wid or not title or not kind or not status:
            errors.append(f"Incomplete frontmatter (need id/title/kind/status) in {rel}")
            continue
        aliases = meta.get("aliases", [])
        if isinstance(aliases, str):
            aliases = [aliases] if aliases else []
        tags = meta.get("tags", [])
        if isinstance(tags, str):
            tags = [tags] if tags else []
        links = meta.get("links", [])
        if isinstance(links, str):
            links = [links] if links else []
        pages.append(
            WikiPage(
                id=wid,
                title=title,
                kind=kind,
                status=status,
                scope=scope,
                path=rel,
                abs_path=path.resolve(),
                aliases=[str(a).strip() for a in aliases if str(a).strip()],
                tags=[str(t).strip() for t in tags if str(t).strip()],
                links=[str(l).strip() for l in links if str(l).strip()],
                body_links=extract_wikilinks(body),
                updated=str(meta.get("updated", "")).strip(),
                raw_frontmatter=meta,
                body=body,
            )
        )
    return pages, errors


def iter_active_markdown_files(root: Path = config.ROOT, globs: tuple[str, ...] = config.ACTIVE_DOC_GLOBS) -> list[Path]:
    seen: dict[Path, None] = {}
    for pattern in globs:
        for path in sorted(root.glob(pattern)):
            if path.is_file():
                seen[path.resolve()] = None
    return list(seen.keys())


def load_searchable_docs(root: Path = config.ROOT, wiki_root: Path | None = None) -> list[SearchDoc]:
    pages, _ = load_wiki_pages(root=root, wiki_root=wiki_root)
    docs: list[SearchDoc] = [
        SearchDoc(
            doc_id=p.id,
            title=p.title,
            path=p.path,
            kind=p.kind,
            status=p.status,
            scope=p.scope,
            aliases=p.aliases,
            links=p.all_links,
            body=p.body,
        )
        for p in pages
    ]
    seen_paths = {p.abs_path for p in pages}
    for path in iter_active_markdown_files(root=root, globs=config.SEARCHABLE_EXTRA_GLOBS):
        if path in seen_paths:
            continue
        try:
            text = path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            continue
        meta, body = parse_frontmatter(text)
        rel = rel_posix(path, root)
        heading_m = re.search(r"^#\s+(.+?)\s*$", body, re.MULTILINE)
        title = str(meta.get("title", "")).strip() or (heading_m.group(1).strip() if heading_m else path.stem)
        is_manuscript = "/正文/" in rel
        default_kind = "manuscript" if is_manuscript else "outline"
        default_status = "current_draft" if is_manuscript else "planned"
        docs.append(
            SearchDoc(
                doc_id=str(meta.get("id", "")).strip() or f"doc:{rel}",
                title=title,
                path=rel,
                kind=str(meta.get("kind", "")).strip() or default_kind,
                status=str(meta.get("status", "")).strip() or default_status,
                scope=str(meta.get("scope", "")).strip() or "project",
                aliases=[],
                links=extract_wikilinks(body),
                body=body,
            )
        )
    return docs


def cjk_index_tokens(text: str) -> str:
    """Turn mixed Chinese/English text into space-separated tokens (CJK unigrams+bigrams + ASCII words)."""
    tokens: list[str] = []
    for word in WORD_RE.findall(text.lower()):
        tokens.append(word)
    for run in CJK_RE.findall(text):
        for ch in run:
            tokens.append(ch)
        for idx in range(len(run) - 1):
            tokens.append(run[idx : idx + 2])
    return " ".join(tokens)


def corpus_fingerprint(docs: list[SearchDoc], root: Path = config.ROOT) -> str:
    h = hashlib.sha1()
    for doc in sorted(docs, key=lambda d: d.path):
        p = root / doc.path
        stat = p.stat()
        h.update(f"{doc.path}:{stat.st_mtime_ns}:{stat.st_size}\n".encode("utf-8"))
    return h.hexdigest()


def ensure_sqlite_index(
    docs: list[SearchDoc],
    *,
    root: Path = config.ROOT,
    db_path: Path | None = None,
) -> Path | None:
    target = db_path or (root / ".cache" / "novel_index.sqlite")
    fp = corpus_fingerprint(docs, root=root)
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        conn = sqlite3.connect(str(target))
    except sqlite3.Error:
        return None
    try:
        cur = conn.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT)")
        row = cur.execute("SELECT value FROM meta WHERE key = 'fingerprint'").fetchone()
        if row and row[0] == fp:
            return target
        cur.execute("DROP TABLE IF EXISTS docs_fts")
        cur.execute(
            "CREATE VIRTUAL TABLE docs_fts USING fts5("
            "doc_id UNINDEXED, path UNINDEXED, title_tok, alias_tok, body_tok, tokenize='unicode61')"
        )
        cur.executemany(
            "INSERT INTO docs_fts (doc_id, path, title_tok, alias_tok, body_tok) VALUES (?, ?, ?, ?, ?)",
            [
                (
                    d.doc_id,
                    d.path,
                    cjk_index_tokens(d.title),
                    cjk_index_tokens(" ".join(d.aliases)),
                    cjk_index_tokens(d.body),
                )
                for d in docs
            ],
        )
        cur.execute("REPLACE INTO meta (key, value) VALUES ('fingerprint', ?)", (fp,))
        conn.commit()
        return target
    except sqlite3.OperationalError:
        return None
    finally:
        conn.close()
