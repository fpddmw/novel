from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import build_story_graph


ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = Path(__file__).with_name("config.json")


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def normalize_path(value: str) -> str:
    return value.replace("\\", "/").strip("/")


def candidate_path(config: dict[str, Any]) -> Path:
    return ROOT / normalize_path(
        config.get("manuscript_relation_candidates_output", "novel_assistant/retrieval/index/manuscript_relation_candidates.jsonl")
    )


def ensure_candidates(config: dict[str, Any]) -> list[dict[str, Any]]:
    path = candidate_path(config)
    if not path.exists():
        build_story_graph.build()
    return load_jsonl(path)


def visible_text(value: Any) -> str:
    if isinstance(value, (dict, list)):
        text = json.dumps(value, ensure_ascii=False, sort_keys=True)
    elif value is None:
        text = ""
    else:
        text = str(value)
    return re.sub(r"\s+", " ", text).strip()


def query_terms(query: str) -> list[str]:
    terms: set[str] = set()
    for token in re.split(r"[\s,，、。！？?；;：:（）()《》\"“”'‘’]+", query):
        token = token.strip()
        if len(token) >= 2:
            terms.add(token)
    return sorted(terms, key=lambda item: (-len(item), item))


def candidate_text(candidate: dict[str, Any]) -> str:
    fields = [
        candidate.get("record_type", ""),
        candidate.get("id", ""),
        candidate.get("name", ""),
        candidate.get("type", ""),
        candidate.get("subject_name", ""),
        candidate.get("predicate", ""),
        candidate.get("object_name", ""),
        candidate.get("source_path", ""),
        candidate.get("source_field", ""),
        candidate.get("source_excerpt", ""),
    ]
    fields.extend(candidate.get("aliases", []))
    fields.extend(candidate.get("tags", []))
    return "\n".join(str(field) for field in fields if field)


def score_candidate(candidate: dict[str, Any], terms: list[str]) -> int:
    text = candidate_text(candidate)
    score = 0
    matched = False
    for term in terms:
        if term in text:
            matched = True
            score += 20 if term in {
                candidate.get("name"),
                candidate.get("subject_name"),
                candidate.get("object_name"),
            } else 8
    if not matched:
        return 0
    if candidate.get("record_type") == "node":
        score += 4
    if candidate.get("predicate") and candidate.get("predicate") != "source_mentions":
        score += 3
    return score


def search_candidates(query: str, *, limit: int = 20, include_mentions: bool = False) -> list[dict[str, Any]]:
    config = load_json(CONFIG_PATH)
    terms = query_terms(query)
    scored: list[tuple[int, dict[str, Any]]] = []
    for candidate in ensure_candidates(config):
        if not include_mentions and candidate.get("record_type") == "edge" and candidate.get("predicate") == "source_mentions":
            continue
        score = score_candidate(candidate, terms)
        if score <= 0:
            continue
        item = dict(candidate)
        item["score"] = score
        scored.append((score, item))
    scored.sort(
        key=lambda item: (
            -item[0],
            item[1].get("source_path", ""),
            item[1].get("source_field", ""),
            item[1].get("record_type", ""),
            item[1].get("name", item[1].get("subject_name", "")),
        )
    )
    return [item for _, item in scored[:limit]]


def render_candidate(candidate: dict[str, Any]) -> str:
    source = f"`{candidate.get('source_path')}` {candidate.get('source_field')}"
    excerpt = visible_text(candidate.get("source_excerpt", ""))
    if len(excerpt) > 120:
        excerpt = excerpt[:119].rstrip() + "…"
    if candidate.get("record_type") == "edge":
        label = f"{candidate.get('subject_name')} --{candidate.get('predicate')}--> {candidate.get('object_name')}"
        kind = "edge"
    else:
        label = f"{candidate.get('name')} `{candidate.get('id')}`"
        kind = candidate.get("type", "node")
    return f"- {label} [{kind}; score={candidate.get('score')}] 来源：{source}；摘录：{excerpt}"


def render_results(query: str, hits: list[dict[str, Any]]) -> str:
    lines = [
        f"# Manuscript Relation Candidates：{query}",
        "",
        "- 边界：这是正文工作稿自动抽取候选，不是主关系图，不是正典。",
        "",
    ]
    if not hits:
        lines.append("- 未命中候选；这不证明正文里不存在，只说明候选抽取没有抓到。")
    else:
        for hit in hits:
            lines.append(render_candidate(hit))
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Search working-draft manuscript relation candidates.")
    parser.add_argument("query", help="自然语言查询")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--include-mentions", action="store_true", help="Include plain source_mentions edges.")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    hits = search_candidates(args.query, limit=args.limit, include_mentions=args.include_mentions)
    if args.json:
        print(json.dumps({"query": args.query, "hits": hits}, ensure_ascii=False, indent=2))
    else:
        print(render_results(args.query, hits))


if __name__ == "__main__":
    main()
