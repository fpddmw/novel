from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import build_story_graph
import tool_utils


ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = Path(__file__).with_name("config.json")

STATUS_ORDER = {
    "stable": 0,
    "current_draft": 1,
    "outline_draft": 2,
    "planned": 3,
    "reference": 4,
    "pending_confirmation": 5,
    "temporary": 6,
    "deprecated": 7,
}

NODE_STATUS_ORDER = {"confirmed": 0, "derived": 1}

SOURCE_AUTHORITY_ORDER = {
    "hard_canon": 0,
    "accepted_manuscript": 1,
    "working_draft": 2,
    "derived_candidate": 3,
    "reference": 4,
    "superseded": 9,
}

SOURCE_AUTHORITY_SCORE = {
    "hard_canon": 8,
    "accepted_manuscript": 6,
    "working_draft": 2,
    "derived_candidate": 0,
    "reference": 0,
    "superseded": -20,
}

PREDICATE_SCORE = {
    "family_or_household_of": 42,
    "delivered_to": 34,
    "publicly_observed": 30,
    "uses_practice": 28,
    "depends_on": 24,
    "works_at": 22,
    "met_or_interacted_with": 18,
    "knows": 12,
    "does_not_know": 12,
    "misreads": 12,
    "appears_in_chapter": 6,
    "located_at": 6,
    "source_mentions": 0,
}

QUERY_STOPWORDS = {
    "什么",
    "怎么",
    "如何",
    "是否",
    "能否",
    "知道",
    "不知道",
    "关系",
    "章节",
    "出现",
    "已经",
    "之后",
    "之前",
    "当前",
    "这个",
    "那个",
}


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


def normalize_text(value: Any) -> str:
    if isinstance(value, (dict, list)):
        text = json.dumps(value, ensure_ascii=False, sort_keys=True)
    elif value is None:
        text = ""
    else:
        text = str(value)
    return re.sub(r"\s+", "", text).lower()


def visible_text(value: Any) -> str:
    if isinstance(value, (dict, list)):
        text = json.dumps(value, ensure_ascii=False, sort_keys=True)
    elif value is None:
        text = ""
    else:
        text = str(value)
    return re.sub(r"\s+", " ", text).strip()


def chinese_ngrams(text: str, min_n: int = 2, max_n: int = 4) -> set[str]:
    grams: set[str] = set()
    for token in re.findall(r"[\u4e00-\u9fffA-Za-z0-9]+", text):
        token = token.lower()
        if len(token) < min_n:
            continue
        for size in range(min_n, min(max_n, len(token)) + 1):
            for index in range(0, len(token) - size + 1):
                grams.add(token[index : index + size])
    return grams


def query_terms(query: str) -> list[str]:
    terms: set[str] = set()
    for token in re.split(r"[\s,，、。！？?；;：:（）()《》\"“”'‘’]+", query):
        token = token.strip()
        if len(token) >= 2 and token not in QUERY_STOPWORDS:
            terms.add(token)
    for gram in chinese_ngrams(query, 2, 3):
        if gram not in QUERY_STOPWORDS:
            terms.add(gram)
    return sorted(terms, key=lambda item: (-len(item), item))


def load_graph() -> tuple[dict[str, dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    config = load_json(CONFIG_PATH)
    nodes_path = ROOT / config.get("story_graph_nodes_output", build_story_graph.DEFAULT_NODES_OUTPUT)
    edges_path = ROOT / config.get("story_graph_edges_output", build_story_graph.DEFAULT_EDGES_OUTPUT)
    build_story_graph.load_or_build(config)
    nodes = {node["id"]: node for node in load_jsonl(nodes_path)}
    edges = load_jsonl(edges_path)
    meta = {
        "nodes_path": nodes_path.relative_to(ROOT).as_posix(),
        "edges_path": edges_path.relative_to(ROOT).as_posix(),
        "node_count": len(nodes),
        "edge_count": len(edges),
    }
    return nodes, edges, meta


def node_search_text(node: dict[str, Any]) -> str:
    parts: list[str] = [
        node.get("id", ""),
        node.get("name", ""),
        node.get("type", ""),
        node.get("canon_layer", ""),
        node.get("canon_status", ""),
        node.get("source_authority", ""),
        node.get("node_status", ""),
        node.get("source_path", ""),
        node.get("source_field", ""),
        node.get("source_excerpt", ""),
    ]
    parts.extend(node.get("aliases", []))
    parts.extend(node.get("tags", []))
    return "\n".join(str(part) for part in parts if part)


def edge_search_text(edge: dict[str, Any]) -> str:
    parts = [
        edge.get("subject_name", ""),
        edge.get("predicate", ""),
        edge.get("object_name", ""),
        edge.get("subject_type", ""),
        edge.get("object_type", ""),
        edge.get("canon_layer", ""),
        edge.get("canon_status", ""),
        edge.get("source_authority", ""),
        edge.get("source_path", ""),
        edge.get("source_field", ""),
        edge.get("source_excerpt", ""),
        edge.get("chapter", ""),
        edge.get("volume", ""),
    ]
    return "\n".join(str(part) for part in parts if part)


def score_node(node: dict[str, Any], query: str, terms: list[str], query_grams: set[str]) -> dict[str, Any] | None:
    text = node_search_text(node)
    norm_text = normalize_text(text)
    norm_query = normalize_text(query)
    score = 0
    reasons: list[str] = []
    matched_aliases: list[str] = []

    names = [node.get("name", "")]
    names.extend(node.get("aliases", []))
    for alias in [name for name in names if name]:
        norm_alias = normalize_text(alias)
        if norm_alias and norm_alias in norm_query:
            score += 120 + min(len(norm_alias), 20)
            reasons.append("exact_alias")
            matched_aliases.append(alias)
        elif norm_query and len(norm_query) >= 2 and norm_query in norm_alias:
            score += 75
            reasons.append("query_inside_alias")
            matched_aliases.append(alias)

    for term in terms:
        norm_term = normalize_text(term)
        if len(norm_term) >= 2 and norm_term in norm_text:
            score += 12 if len(norm_term) >= 4 else 7
            reasons.append("term_hit")

    node_grams = chinese_ngrams(text)
    overlap = query_grams & node_grams
    if score == 0 and len(overlap) >= 3:
        score += len(overlap) * 4
        reasons.append("ngram_fallback")
    elif overlap:
        score += min(len(overlap), 8)

    if node.get("node_status") == "confirmed":
        score += 8
    if node.get("canon_status") in {"stable", "current_draft"}:
        score += 5
    score += SOURCE_AUTHORITY_SCORE.get(node.get("source_authority", "derived_candidate"), 0)
    if score <= 0:
        return None

    item = dict(node)
    item["score"] = score
    item["match_reasons"] = sorted(set(reasons))
    item["matched_aliases"] = sorted(set(matched_aliases))
    return item


def match_nodes(
    nodes: dict[str, dict[str, Any]],
    query: str,
    *,
    max_nodes: int,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[str]]:
    terms = query_terms(query)
    query_grams = chinese_ngrams(query)
    matches: list[dict[str, Any]] = []
    alias_to_nodes: dict[str, list[str]] = {}

    for node in nodes.values():
        hit = score_node(node, query, terms, query_grams)
        if not hit:
            continue
        matches.append(hit)
        for alias in hit.get("matched_aliases", []):
            alias_to_nodes.setdefault(alias, []).append(hit["id"])

    matches.sort(
        key=lambda item: (
            -item.get("score", 0),
            NODE_STATUS_ORDER.get(item.get("node_status", ""), 9),
            SOURCE_AUTHORITY_ORDER.get(item.get("source_authority", ""), 99),
            STATUS_ORDER.get(item.get("canon_status", ""), 99),
            item.get("type", ""),
            item.get("name", ""),
        )
    )

    ambiguous: list[dict[str, Any]] = []
    for alias, node_ids in sorted(alias_to_nodes.items()):
        unique = sorted(set(node_ids))
        if len(unique) > 1:
            ambiguous.append(
                {
                    "matched_alias": alias,
                    "node_ids": unique,
                    "node_names": [nodes[node_id].get("name", node_id) for node_id in unique if node_id in nodes],
                }
            )

    missing = []
    if not matches:
        missing.append("未命中明确节点；需要回到正本或补充实体词典，不能据此判定材料不存在。")

    return matches[:max_nodes], ambiguous, missing


def score_edge(edge: dict[str, Any], query: str, terms: list[str], query_grams: set[str], seed_ids: set[str], hop: int) -> int:
    text = edge_search_text(edge)
    norm_text = normalize_text(text)
    score = 80 if edge.get("subject") in seed_ids or edge.get("object") in seed_ids else 42
    score -= max(hop - 1, 0) * 16
    for term in terms:
        norm_term = normalize_text(term)
        if len(norm_term) >= 2 and norm_term in norm_text:
            score += 10 if len(norm_term) >= 4 else 6
    overlap = query_grams & chinese_ngrams(text)
    score += min(len(overlap), 10)
    if edge.get("canon_status") in {"stable", "current_draft"}:
        score += 7
    if edge.get("node_status") == "confirmed":
        score += 4
    score += SOURCE_AUTHORITY_SCORE.get(edge.get("source_authority", "derived_candidate"), 0)
    score += PREDICATE_SCORE.get(edge.get("predicate", ""), 0)
    return score


def expand_edges(
    nodes: dict[str, dict[str, Any]],
    edges: list[dict[str, Any]],
    matched_nodes: list[dict[str, Any]],
    query: str,
    *,
    hops: int,
    max_edges: int,
) -> list[dict[str, Any]]:
    seed_ids = {node["id"] for node in matched_nodes}
    if not seed_ids:
        return []

    terms = query_terms(query)
    query_grams = chinese_ngrams(query)
    frontier = set(seed_ids)
    seen_edge_ids: set[str] = set()
    expanded: list[dict[str, Any]] = []

    for hop in range(1, max(1, hops) + 1):
        next_frontier: set[str] = set()
        for edge in edges:
            if edge.get("id") in seen_edge_ids:
                continue
            subject = edge.get("subject")
            obj = edge.get("object")
            if subject not in frontier and obj not in frontier:
                continue
            seen_edge_ids.add(edge.get("id", ""))
            enriched = dict(edge)
            enriched["hop"] = hop
            enriched["score"] = score_edge(edge, query, terms, query_grams, seed_ids, hop)
            if subject in nodes:
                enriched["subject_node"] = {
                    "id": subject,
                    "name": nodes[subject].get("name"),
                    "type": nodes[subject].get("type"),
                    "node_status": nodes[subject].get("node_status"),
                }
            if obj in nodes:
                enriched["object_node"] = {
                    "id": obj,
                    "name": nodes[obj].get("name"),
                    "type": nodes[obj].get("type"),
                    "node_status": nodes[obj].get("node_status"),
                }
            expanded.append(enriched)
            if subject and subject not in seed_ids:
                next_frontier.add(subject)
            if obj and obj not in seed_ids:
                next_frontier.add(obj)
        frontier = next_frontier - seed_ids
        if not frontier:
            break

    expanded.sort(
        key=lambda item: (
            item.get("hop", 99),
            -item.get("score", 0),
            SOURCE_AUTHORITY_ORDER.get(item.get("source_authority", ""), 99),
            STATUS_ORDER.get(item.get("canon_status", ""), 99),
            item.get("predicate", ""),
            item.get("source_path", ""),
            item.get("source_field", ""),
        )
    )
    return expanded[:max_edges]


def query_graph(query: str, *, max_nodes: int = 8, max_edges: int = 24, hops: int = 2) -> dict[str, Any]:
    nodes, edges, meta = load_graph()
    matched, ambiguous, missing = match_nodes(nodes, query, max_nodes=max_nodes)
    expanded = expand_edges(nodes, edges, matched, query, hops=hops, max_edges=max_edges)
    return {
        "query": query,
        "graph": meta,
        "matched_nodes": matched,
        "expanded_edges": expanded,
        "ambiguous_matches": ambiguous,
        "missing_or_ambiguous": missing,
        "truth_boundary": "Story graph results are derived retrieval support. source_authority marks whether an item comes from hard canon, accepted manuscript, working draft, or a candidate layer; source Markdown/JSON/YAML remains authoritative.",
    }


def render_result(result: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append(f"# Relationship Graph Query：{result['query']}")
    lines.append("")
    lines.append(f"- 图谱：`{result['graph']['nodes_path']}` / `{result['graph']['edges_path']}`")
    lines.append(f"- 规模：{result['graph']['node_count']} nodes，{result['graph']['edge_count']} edges")
    lines.append("- 边界：图谱是派生检索支持，不替代 Markdown/JSON/YAML 正本判断。")
    lines.append("")
    lines.append("## 命中节点")
    if not result["matched_nodes"]:
        lines.append("- 未命中节点。")
    for node in result["matched_nodes"]:
        aliases = "、".join(node.get("matched_aliases", [])) or "n/a"
        reasons = "、".join(node.get("match_reasons", [])) or "n/a"
        lines.append(
            f"- {node.get('name')} `{node.get('id')}` "
            f"[{node.get('type')}/{node.get('node_status')}; {node.get('canon_status')}; authority={node.get('source_authority', 'derived_candidate')}] "
            f"score={node.get('score')}；命中={aliases}；原因={reasons}；"
            f"来源=`{node.get('source_path')}`；字段=`{node.get('source_field')}`；confidence={node.get('confidence')}"
        )
    lines.append("")
    lines.append("## 扩展关系")
    if not result["expanded_edges"]:
        lines.append("- 没有可扩展关系。")
    for edge in result["expanded_edges"]:
        scope = []
        if edge.get("volume") is not None:
            scope.append(f"volume={edge.get('volume')}")
        if edge.get("chapter") is not None:
            scope.append(f"chapter={edge.get('chapter')}")
        scope_text = "；".join(scope) if scope else "project"
        excerpt = visible_text(edge.get("source_excerpt", ""))
        if len(excerpt) > 90:
            excerpt = excerpt[:89].rstrip() + "…"
        lines.append(
            f"- hop{edge.get('hop')} {edge.get('subject_name')} "
            f"--{edge.get('predicate')}--> {edge.get('object_name')} "
            f"[{edge.get('canon_status')}; authority={edge.get('source_authority', 'derived_candidate')}; edge_node_status={edge.get('node_status')}; confidence={edge.get('confidence')}] "
            f"范围={scope_text}；来源=`{edge.get('source_path')}`；字段=`{edge.get('source_field')}`；摘录={excerpt}"
        )
    lines.append("")
    lines.append("## 缺失或歧义")
    any_issue = False
    for item in result.get("ambiguous_matches", []):
        any_issue = True
        lines.append(f"- 别名 `{item['matched_alias']}` 同时命中：" + "、".join(item.get("node_names", [])))
    for item in result.get("missing_or_ambiguous", []):
        any_issue = True
        lines.append(f"- {item}")
    if not any_issue:
        lines.append("- 未发现别名歧义；未命中不等于不存在，必要时仍应回源文件核对。")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Query the derived story-world relationship graph.")
    parser.add_argument("query", help="自然语言问题")
    parser.add_argument("--nodes", type=int, default=8, help="Maximum matched nodes.")
    parser.add_argument("--edges", type=int, default=24, help="Maximum expanded edges.")
    parser.add_argument("--hops", type=int, default=2, choices=(1, 2), help="Graph expansion depth.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
    parser.add_argument("--output", default=None, help="Optional text report output path.")
    parser.add_argument("--markdown", dest="output", default=None, help="Alias for --output.")
    parser.add_argument("--json-output", default=None, help="Optional JSON report output path.")
    parser.add_argument("--no-write", action="store_true", help="Print report output without writing files.")
    parser.add_argument("--force-rebuild", action="store_true", help="Rebuild the story graph before querying.")
    args = parser.parse_args()

    if args.force_rebuild:
        build_story_graph.build()
    result = query_graph(args.query, max_nodes=args.nodes, max_edges=args.edges, hops=args.hops)
    if args.json_output and not args.no_write:
        tool_utils.write_json_if_allowed(tool_utils.resolve_output_path(args.json_output), result)
    if args.json:
        rendered = json.dumps(result, ensure_ascii=False, indent=2)
    else:
        rendered = render_result(result)
    if args.output and not args.no_write:
        output = tool_utils.resolve_output_path(args.output)
        tool_utils.write_text_if_allowed(output, rendered)
        print(f"story graph query -> {output}")
    else:
        print(rendered)


if __name__ == "__main__":
    main()
