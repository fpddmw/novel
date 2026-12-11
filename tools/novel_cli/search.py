from __future__ import annotations

import re
import sqlite3
from pathlib import Path
from typing import Any

from . import config, store


def split_terms(query: str) -> list[str]:
    raw_terms = [t.strip() for t in re.split(r"[\s,，、/；;|]+", query) if t.strip()]
    return raw_terms or ([query.strip()] if query.strip() else [])


def build_snippet(body: str, terms: list[str], limit: int = 240) -> str:
    clean = store.WIKILINK_RE.sub(lambda m: m.group(2) or m.group(1), body)
    paragraphs = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n[ \t]*\n", clean) if p.strip()]
    best = ""
    best_hits = -1
    for para in paragraphs:
        if para.startswith("#"):
            continue
        low = para.lower()
        hits = sum(1 for t in terms if t.lower() in low)
        if hits > best_hits:
            best_hits = hits
            best = para
    if not best and paragraphs:
        best = paragraphs[0]
    return best[: limit - 1].rstrip() + "…" if len(best) > limit else best


def fts_scores(
    db_path: Path | None,
    terms: list[str],
) -> dict[str, float]:
    if db_path is None or not db_path.exists():
        return {}
    token_groups: list[str] = []
    for term in terms:
        toks = store.cjk_index_tokens(term).split()
        if toks:
            # Prefer bigrams when available for CJK terms, keep words for ASCII
            preferred = [t for t in toks if len(t) >= 2] or toks
            token_groups.extend(preferred)
    if not token_groups:
        return {}
    unique_toks = list(dict.fromkeys(token_groups))[:24]
    fts_query = " OR ".join(f'"{t}"' for t in unique_toks)
    scores: dict[str, float] = {}
    conn = sqlite3.connect(str(db_path))
    try:
        rows = conn.execute(
            "SELECT path, bm25(docs_fts, 4.0, 3.0, 1.0) AS rank "
            "FROM docs_fts WHERE docs_fts MATCH ? ORDER BY rank LIMIT 80",
            (fts_query,),
        ).fetchall()
        for path, rank in rows:
            # bm25 returns negative scores in SQLite (more negative = better)
            scores[path] = max(0.0, -float(rank))
    except sqlite3.Error:
        return {}
    finally:
        conn.close()
    return scores


def search_docs(
    query: str,
    *,
    root: Path = config.ROOT,
    wiki_root: Path | None = None,
    db_path: Path | None = None,
    kind: str | None = None,
    status: str | None = None,
    top_k: int = 10,
    hops: int = 0,
    include_meta: bool = False,
) -> dict[str, Any]:
    docs = store.load_searchable_docs(root=root, wiki_root=wiki_root)
    doc_by_id = {d.doc_id: d for d in docs}
    terms = split_terms(query)
    if not terms:
        return {"query": query, "results": [], "expanded": []}

    index_path = store.ensure_sqlite_index(docs, root=root, db_path=db_path)
    bm25_map = fts_scores(index_path, terms)

    scored: list[tuple[float, store.SearchDoc, list[str]]] = []
    for doc in docs:
        if not include_meta and doc.scope == "methodology":
            continue
        if kind and doc.kind != kind:
            continue
        if status and doc.status != status:
            continue

        score = bm25_map.get(doc.path, 0.0)
        reasons: list[str] = []
        title_low = doc.title.lower()
        body_low = doc.body.lower()
        aliases_low = [a.lower() for a in doc.aliases]

        for term in terms:
            t = term.lower()
            if t == doc.doc_id.lower():
                score += 20.0
                reasons.append(f"id:{term}")
            elif t == title_low:
                score += 16.0
                reasons.append(f"title:{term}")
            elif t in title_low:
                score += 9.0
                reasons.append(f"title~:{term}")
            if any(t == a for a in aliases_low):
                score += 14.0
                reasons.append(f"alias:{term}")
            elif any(t in a for a in aliases_low):
                score += 7.0
                reasons.append(f"alias~:{term}")
            hits = body_low.count(t)
            if hits:
                score += min(hits, 8) * 1.8
                reasons.append(f"body×{hits}:{term}")

        if score <= 0:
            continue

        # Gentle authority nudge: stable/current_draft slightly ahead of planned on ties
        tier_bonus = max(0.0, (6 - config.STATUS_PRIORITY.get(doc.status, 5)) * 0.25)
        scored.append((round(score + tier_bonus, 3), doc, reasons))

    scored.sort(key=lambda item: (-item[0], config.STATUS_PRIORITY.get(item[1].status, 9), item[1].path))
    primary = scored[:top_k]
    primary_ids = {doc.doc_id for _, doc, _ in primary}

    results = [
        {
            "id": doc.doc_id,
            "title": doc.title,
            "path": doc.path,
            "kind": doc.kind,
            "status": doc.status,
            "scope": doc.scope,
            "score": sc,
            "matches": reasons,
            "snippet": build_snippet(doc.body, terms),
        }
        for sc, doc, reasons in primary
    ]

    expanded: list[dict[str, Any]] = []
    if hops > 0 and primary:
        frontier = list(primary_ids)
        seen = set(primary_ids)
        for hop in range(1, hops + 1):
            next_frontier: list[str] = []
            for src_id in frontier:
                src = doc_by_id.get(src_id)
                if not src:
                    continue
                for target_id in src.links:
                    if target_id in seen:
                        continue
                    target = doc_by_id.get(target_id)
                    if not target:
                        continue
                    if not include_meta and target.scope == "methodology":
                        continue
                    if target.status in config.PROJECTION_EXCLUDED_STATUSES:
                        continue
                    seen.add(target_id)
                    next_frontier.append(target_id)
                    expanded.append({
                        "id": target.doc_id,
                        "title": target.title,
                        "path": target.path,
                        "kind": target.kind,
                        "status": target.status,
                        "hop": hop,
                        "linked_from": src.doc_id,
                        "snippet": build_snippet(target.body, terms, limit=180),
                    })
            frontier = next_frontier

    return {
        "query": query,
        "results": results,
        "expanded": expanded[: max(6, top_k)],
    }


def format_search_text(payload: dict[str, Any]) -> str:
    lines = [f"# Search: {payload['query']}"]
    if not payload["results"]:
        lines.append("\n(No matches)")
        return "\n".join(lines)
    for idx, item in enumerate(payload["results"], 1):
        lines.append(
            f"\n{idx}. **{item['title']}** `{item['id']}` "
            f"[{item['kind']}/{item['status']}] (score={item['score']}) — `{item['path']}`"
        )
        if item["snippet"]:
            lines.append(f"   {item['snippet']}")
    if payload["expanded"]:
        lines.append("\n## Linked Context (hop expansion)")
        for item in payload["expanded"]:
            lines.append(
                f"- **{item['title']}** `{item['id']}` [{item['kind']}/{item['status']}] "
                f"(from `{item['linked_from']}`) — `{item['path']}`"
            )
            if item["snippet"]:
                lines.append(f"  {item['snippet']}")
    return "\n".join(lines)


def build_context_pack(
    query: str,
    *,
    mode: str = "prose",
    root: Path = config.ROOT,
    wiki_root: Path | None = None,
    db_path: Path | None = None,
    top_k: int = 8,
    hops: int = 1,
) -> str:
    payload = search_docs(
        query,
        root=root,
        wiki_root=wiki_root,
        db_path=db_path,
        top_k=top_k,
        hops=hops,
    )
    docs_by_path = {d.path: d for d in store.load_searchable_docs(root=root, wiki_root=wiki_root)}

    mode_notes = {
        "prose": "用途：正文起草或扩写参考。优先遵守 stable 边界，勿将 planned 规划误写成角色当下已知事实。",
        "plot": "用途：剧情讨论与大纲深化参考。优先审视因果、人物选择与代价，勿让规划惯性压过现场逻辑。",
        "external": "用途：外部 AI 协作参考包。严禁擅自修改既定设定、提前揭露未揭示秘密或写入 Wiki。",
    }
    lines = [
        f"# 上下文协作包：{query}",
        "",
        f"- mode: `{mode}`",
        f"- boundary: 临时打包视图，非正本。{mode_notes.get(mode, '')}",
        "",
    ]

    tier_order = [
        ("稳定边界 (stable)", {"stable"}),
        ("当前稿事实 (current_draft)", {"current_draft"}),
        ("规划与大纲 (planned / outline_draft)", {"planned", "outline_draft"}),
        ("参考资料 (reference)", {"reference"}),
    ]

    for label, statuses in tier_order:
        matched = [item for item in payload["results"] if item["status"] in statuses]
        if not matched:
            continue
        lines.append(f"## {label}")
        lines.append("")
        for item in matched:
            doc = docs_by_path.get(item["path"])
            lines.append(f"### {item['title']} (`{item['id']}`)")
            lines.append(f"- 来源：`{item['path']}` | 类型：`{item['kind']}` | 状态：`{item['status']}`")
            lines.append("")
            if doc:
                body = store.WIKILINK_RE.sub(lambda m: m.group(2) or m.group(1), doc.body.strip())
                excerpt = body[:1800] + ("\n\n…（正文过长已截断，完整内容请直接读源文件）" if len(body) > 1800 else "")
                lines.append(excerpt)
                lines.append("")

    if payload["expanded"]:
        lines.append("## 关联扩展（一跳 Wiki 链接）")
        lines.append("")
        for item in payload["expanded"]:
            lines.append(
                f"- **{item['title']}** (`{item['id']}`, `{item['status']}`, 来源 `{item['path']}`, 自 `{item['linked_from']}`): "
                f"{item['snippet']}"
            )
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"
