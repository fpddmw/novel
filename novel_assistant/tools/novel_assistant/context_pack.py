from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

import tool_utils

ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = Path(__file__).with_name("config.json")

MODE_LABELS = {
    "scene": "场景推演",
    "dialogue": "对话生成",
    "brainstorm": "剧情发散",
    "continuity": "连续性与剧情因果诊断",
    "historical": "历史机制与物质文化参考",
    "style": "叙事执行审查",
    "sync": "设定更新同步"
}

MODE_TAG_BOOSTS = {
    "scene": ["人物", "时间线", "章节规划", "伏笔", "正文", "knowledge_boundaries", "timeline_positions", "info_debts", "stable", "current_draft", "social_role"],
    "dialogue": ["人物", "文风样本", "伏笔", "正文", "style_rule", "voice_library", "knowledge_boundaries", "info_debts", "character_baseline", "relationship_baseline", "social_role"],
    "brainstorm": ["人物", "势力", "伏笔", "info_debts", "knowledge_boundaries", "timeline_positions", "stable", "current_draft", "character_baseline", "relationship_baseline", "faction_definition", "social_role"],
    "continuity": ["时间线", "章节规划", "伏笔", "editorial_rule", "volume_outline", "knowledge_boundaries", "timeline_positions", "info_debts", "draft_continuity", "knowledge_boundary", "current_draft", "social_role"],
    "historical": ["知识库", "术语", "world_reference", "mechanism", "reference", "stable", "glossary", "sources", "wiki", "social_role"],
    "style": ["文风样本", "style_rule", "markdown", "voice_library"],
    "sync": ["知识库", "knowledge_card", "术语", "伏笔", "时间线", "info_debts", "knowledge_boundaries", "timeline_positions", "voice_library", "stable", "current_draft", "canon_policy"]
}

CANON_STATUS_ORDER = {
    "stable": 0,
    "current_draft": 1,
    "outline_draft": 2,
    "planned": 3,
    "reference": 4,
    "pending_confirmation": 5,
    "temporary": 6,
    "deprecated": 7,
}

MODE_CANON_LAYER_BOOSTS = {
    "scene": {"character_baseline", "relationship_baseline", "draft_continuity", "knowledge_boundary", "information_boundary"},
    "dialogue": {"character_baseline", "relationship_baseline", "knowledge_boundary"},
    "brainstorm": {"plot_planning", "faction_definition", "information_boundary", "draft_continuity"},
    "continuity": {"hard_setting", "character_baseline", "faction_definition", "draft_continuity", "knowledge_boundary", "information_boundary"},
    "historical": {"hard_setting", "faction_definition", "terminology", "plot_planning"},
    "style": {"character_baseline", "relationship_baseline", "style_reference"},
    "sync": {"hard_setting", "character_baseline", "relationship_baseline", "faction_definition", "terminology", "draft_continuity", "knowledge_boundary", "information_boundary"},
}

MATERIAL_TIERS = {
    "strong_boundary": {
        "label": "强边界",
        "note": "稳定设定、人物基线、势力定义、术语和长期关系。它们约束创作，但不替代页面判断。",
    },
    "current_page": {
        "label": "当前页面与现稿连续性",
        "note": "已写正文、当前章状态、人物当前知识和现稿中已经发生的事。它们优先决定此刻能否成立。",
    },
    "variable_space": {
        "label": "可变空间",
        "note": "信息债、伏笔、知识边界和开放关系。它们提示哪里可以发散，而不是要求固定解法。",
    },
    "planning_material": {
        "label": "规划材料",
        "note": "大纲、章节计划和未来 payoff。它们提供方向，但不能提前压倒当前场景。",
    },
    "reference_material": {
        "label": "参照材料",
        "note": "历史、物质文化、世界机制和来源记录。它们提供类比与质感，不自动变成世界规则。",
    },
    "voice_style": {
        "label": "声口、文风与方法论",
        "note": "人物声口、文风样本和作者偏好。它们约束表达方式，不决定剧情事实。",
    },
    "support_context": {
        "label": "辅助上下文",
        "note": "其它可能有帮助的项目材料。使用前仍需回到来源状态判断。",
    },
}

DEFAULT_TIER_ORDER = [
    "strong_boundary",
    "current_page",
    "variable_space",
    "reference_material",
    "voice_style",
    "planning_material",
    "support_context",
]

MODE_TIER_ORDER = {
    "brainstorm": [
        "current_page",
        "strong_boundary",
        "variable_space",
        "voice_style",
        "reference_material",
        "planning_material",
        "support_context",
    ],
    "scene": [
        "strong_boundary",
        "current_page",
        "variable_space",
        "voice_style",
        "reference_material",
        "planning_material",
        "support_context",
    ],
    "dialogue": [
        "strong_boundary",
        "current_page",
        "voice_style",
        "variable_space",
        "planning_material",
        "reference_material",
        "support_context",
    ],
    "continuity": [
        "strong_boundary",
        "current_page",
        "variable_space",
        "planning_material",
        "reference_material",
        "voice_style",
        "support_context",
    ],
    "historical": [
        "strong_boundary",
        "reference_material",
        "current_page",
        "variable_space",
        "planning_material",
        "voice_style",
        "support_context",
    ],
    "style": [
        "voice_style",
        "current_page",
        "strong_boundary",
        "variable_space",
        "planning_material",
        "reference_material",
        "support_context",
    ],
}

MODE_TIER_CAPS = {
    "brainstorm": {
        "planning_material": 3,
        "reference_material": 3,
        "voice_style": 3,
        "support_context": 2,
    },
    "scene": {
        "planning_material": 2,
        "reference_material": 3,
        "support_context": 2,
    },
    "dialogue": {
        "planning_material": 2,
        "reference_material": 2,
        "support_context": 2,
    },
}

MODE_TIER_SCORE_ADJUST = {
    "brainstorm": {
        "current_page": 16,
        "strong_boundary": 10,
        "variable_space": 14,
        "voice_style": 6,
        "reference_material": 3,
        "planning_material": -12,
    },
    "scene": {
        "strong_boundary": 12,
        "current_page": 16,
        "variable_space": 10,
        "voice_style": 7,
        "planning_material": -14,
    },
    "dialogue": {
        "strong_boundary": 12,
        "current_page": 14,
        "voice_style": 14,
        "variable_space": 8,
        "planning_material": -12,
    },
    "continuity": {
        "strong_boundary": 16,
        "current_page": 14,
        "variable_space": 10,
        "planning_material": -2,
    },
    "historical": {
        "reference_material": 14,
        "strong_boundary": 8,
        "current_page": 4,
    },
    "style": {
        "voice_style": 16,
        "current_page": 10,
        "strong_boundary": 8,
        "planning_material": -10,
    },
}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def ensure_index(config: dict[str, Any]) -> dict[str, Any]:
    import build_index
    return build_index.load_or_build(config)


def ensure_wiki_index(config: dict[str, Any]) -> dict[str, Any]:
    import build_wiki_index
    return build_wiki_index.load_or_build(config)


def ensure_canon_relations(config: dict[str, Any]) -> dict[str, Any]:
    import build_canon_relations
    return build_canon_relations.load_or_build(config)


def ensure_story_graph(config: dict[str, Any]) -> dict[str, Any]:
    import build_story_graph
    return build_story_graph.load_or_build(config)


def flatten_entities(index: dict[str, Any]) -> list[dict[str, Any]]:
    flat: list[dict[str, Any]] = []
    data = index.get("entity_dictionary", {})
    for group in ("characters", "factions", "locations", "terms"):
        for item in data.get(group, []):
            names = [item.get("name", "")]
            names.extend(item.get("aliases", []))
            flat.append(
                {
                    "group": group,
                    "id": item.get("id", item.get("name", "")),
                    "name": item.get("name", ""),
                    "aliases": [name for name in names if name],
                    "tags": item.get("tags", [])
                }
            )
    return flat


def matched_entities(query: str, flat_entities: list[dict[str, Any]]) -> list[dict[str, Any]]:
    hits: list[dict[str, Any]] = []
    seen: set[str] = set()
    for entity in flat_entities:
        for alias in entity["aliases"]:
            if alias and alias in query and entity["id"] not in seen:
                seen.add(entity["id"])
                hit = dict(entity)
                hit["matched_alias"] = alias
                hits.append(hit)
    return hits


def query_keywords(query: str, entity_hits: list[dict[str, Any]]) -> list[str]:
    keywords: set[str] = set()
    for entity in entity_hits:
        keywords.add(entity["name"])
        keywords.add(entity["matched_alias"])

    for chapter_ref in re.findall(r"第[一二三四五六七八九十百\d]+章", query):
        keywords.add(chapter_ref)

    cleaned = re.sub(
        r"(帮我|想想|现在|感觉|有点|接下来|怎么|如何|什么|为什么|是否|能否|可以|会|在|后|前|收到|发生|之后|之前|这个|那个|他们|她们|我们|问题|对话|推演|场景|剧情|小说|写|生成)",
        " ",
        query
    )
    weak_fragments = {
        "第一", "第二", "第三", "第四", "第五", "第六", "第七", "第八", "第九", "第十",
        "之前", "之后", "现在", "感觉", "有点", "帮我", "想想", "怎么", "如何", "什么",
        "可以", "发生", "接下", "下来", "小说", "推进", "进感", "问题", "剧情"
    }
    for token in re.split(r"[\s,，、。！？?；;：:（）()《》\"“”]+", cleaned):
        token = token.strip()
        if len(token) >= 2:
            keywords.add(token)

            if re.search(r"[\u4e00-\u9fff]", token) and 4 <= len(token) <= 10:
                for fragment in (token[:2], token[-2:]):
                    if fragment not in weak_fragments and not re.fullmatch(r"第[一二三四五六七八九十\d]", fragment):
                        keywords.add(fragment)

    stopwords = {
        "怎么", "如何", "什么", "对话", "收到", "以后", "这个", "那个",
        "他们", "然后", "是否", "能否", "发生", "之后", "之前", "帮我", "想想",
        "现在", "感觉", "有点", "接下来", "可以", "第一", "小说"
    }
    return sorted(k for k in keywords if k and k not in stopwords)


def material_tier_label(tier: str) -> str:
    return MATERIAL_TIERS.get(tier, MATERIAL_TIERS["support_context"])["label"]


def material_tier_note(tier: str) -> str:
    return MATERIAL_TIERS.get(tier, MATERIAL_TIERS["support_context"])["note"]


def tier_order(mode: str) -> list[str]:
    order = MODE_TIER_ORDER.get(mode, DEFAULT_TIER_ORDER)
    return order + [tier for tier in DEFAULT_TIER_ORDER if tier not in order]


def tier_sort_value(mode: str, tier: str) -> int:
    order = tier_order(mode)
    return order.index(tier) if tier in order else len(order)


def classify_by_status_layer_path(status: str, layer: str, path: str, tags: set[str], kind: str = "", scope: str = "") -> str:
    path = path.replace("\\", "/")
    if kind in {"author_preference", "agent_memory", "guide"} and scope == "methodology":
        return "voice_style"
    if layer == "style_reference" or tags & {"style_reference", "style_rule", "voice_library", "文风样本"}:
        return "voice_style"
    if layer == "historical_reference" or status == "reference" or tags & {"historical_reference", "world_reference", "reference", "sources", "mechanism"}:
        return "reference_material"
    if layer == "plot_planning" or status in {"planned", "outline_draft"} or tags & {"plot_planning", "chapter_plan", "volume_outline", "planned", "outline_draft"} or "第一卷/大纲" in path or "后续章节规划" in path:
        return "planning_material"
    if layer in {"information_boundary"} or tags & {"info_debts", "foreshadowing", "information_boundary"}:
        return "variable_space"
    if status == "current_draft" or layer in {"draft_continuity", "knowledge_boundary"} or tags & {"current_draft", "draft_continuity", "knowledge_boundary"} or "第一卷/正文/" in path:
        return "current_page"
    if status == "stable" or layer in {"hard_setting", "character_baseline", "relationship_baseline", "faction_definition", "terminology", "canon_governance"} or tags & {"stable", "hard_setting", "character_baseline", "relationship_baseline", "faction_definition", "terminology"}:
        return "strong_boundary"
    return "support_context"


def classify_chunk_material(chunk: dict[str, Any]) -> str:
    tags = set(chunk.get("tags", []))
    status = chunk.get("canon_status") or next((tag for tag in ("stable", "current_draft", "outline_draft", "planned", "reference", "temporary", "deprecated") if tag in tags), "")
    layer = chunk.get("canon_layer") or next((tag for tag in (
        "hard_setting",
        "character_baseline",
        "relationship_baseline",
        "faction_definition",
        "terminology",
        "draft_continuity",
        "knowledge_boundary",
        "information_boundary",
        "plot_planning",
        "style_reference",
        "historical_reference",
    ) if tag in tags), "")
    return classify_by_status_layer_path(status, layer, chunk.get("path", ""), tags)


def classify_wiki_material(page: dict[str, Any]) -> str:
    tags = set(page.get("tags", []))
    return classify_by_status_layer_path(
        page.get("status", ""),
        page.get("canon_layer", ""),
        page.get("path", ""),
        tags,
        kind=page.get("kind", ""),
        scope=page.get("scope", ""),
    )


def classify_assertion_material(assertion: dict[str, Any]) -> str:
    return classify_by_status_layer_path(
        assertion.get("canon_status", ""),
        assertion.get("canon_layer", ""),
        assertion.get("source_path", ""),
        set(),
    )


def annotate_chunk_material(chunk: dict[str, Any], mode: str) -> dict[str, Any]:
    item = dict(chunk)
    tier = classify_chunk_material(item)
    item["material_tier"] = tier
    item["material_tier_label"] = material_tier_label(tier)
    item["material_tier_note"] = material_tier_note(tier)
    item["rank_score"] = item.get("score", 0) + MODE_TIER_SCORE_ADJUST.get(mode, {}).get(tier, 0)
    return item


def score_chunk(
    chunk: dict[str, Any],
    query: str,
    keywords: list[str],
    entity_hits: list[dict[str, Any]],
    mode: str
) -> int:
    text = chunk.get("text", "")
    path = chunk.get("path", "")
    if mode != "sync" and path.endswith(("knowledge_base/entities.json", "knowledge_base/sources.json")):
        return 0
    score = 0
    chunk_entity_ids = {item["id"] for item in chunk.get("entities", [])}
    query_entity_ids = {item["id"] for item in entity_hits}

    score += 32 * len(chunk_entity_ids & query_entity_ids)

    for entity in entity_hits:
        for alias in entity.get("aliases", []):
            if alias and alias in text:
                score += 10

    for keyword in keywords:
        if len(keyword) < 2:
            continue
        if keyword in text:
            score += 3 if len(keyword) <= 3 else 5
        if keyword in chunk.get("title", ""):
            score += 4

    tags = set(chunk.get("tags", []))
    for boost_tag in MODE_TAG_BOOSTS.get(mode, []):
        if boost_tag in tags or any(boost_tag in tag for tag in tags):
            score += 6

    if "knowledge_base/characters" in path and any(e["group"] == "characters" for e in entity_hits):
        score += 12
    if "knowledge_base/foreshadowing" in path:
        score += 8
    if "knowledge_base/info_debts" in path:
        score += 10
    if "knowledge_base/knowledge_boundaries" in path:
        score += 10
    if "knowledge_base/timelines" in path:
        score += 7
    if "knowledge_base/timeline_positions" in path:
        score += 8
    if "knowledge_base/voice_library" in path:
        score += 10 if mode in {"dialogue", "scene", "style"} else 4
    if "knowledge_base/style_samples" in path or path == "创作指令.md":
        score += 7 if mode in {"dialogue", "style", "scene"} else 2
    if "第一卷/正文" in path:
        score += 3 if tags & {"planned", "outline_draft"} else 8
    if "第一卷/大纲" in path or "后续章节规划" in path:
        score += 5
    if mode in {"brainstorm", "scene", "dialogue"} and (tags & {"plot_planning", "planned", "outline_draft"} or "第一卷/大纲" in path or "后续章节规划" in path):
        score -= 8
    if mode == "brainstorm":
        if tags & {"info_debts", "foreshadowing", "information_boundary"}:
            score += 8
        if tags & {"current_draft", "draft_continuity"} or "第一卷/正文" in path:
            score += 8
        if tags & {"stable", "character_baseline", "relationship_baseline", "faction_definition", "hard_setting"}:
            score += 6

    if query and query in text:
        score += 20
    return score


def top_chunks(index: dict[str, Any], query: str, mode: str, top_k: int) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[str]]:
    flat = flatten_entities(index)
    hits = matched_entities(query, flat)
    keywords = query_keywords(query, hits)
    scored: list[tuple[int, int, dict[str, Any]]] = []
    for chunk in index.get("chunks", []):
        score = score_chunk(chunk, query, keywords, hits, mode)
        if score > 0:
            item = dict(chunk)
            item["score"] = score
            item = annotate_chunk_material(item, mode)
            scored.append((int(item["rank_score"]), score, item))
    scored.sort(
        key=lambda item: (
            -item[0],
            tier_sort_value(mode, item[2].get("material_tier", "support_context")),
            -item[1],
            item[2].get("path", ""),
            item[2].get("chunk_index", 0),
        )
    )
    selected = []
    delayed: list[dict[str, Any]] = []
    seen_paths: dict[str, int] = {}
    seen_tiers: dict[str, int] = {}
    caps = MODE_TIER_CAPS.get(mode, {})
    for _rank_score, score, chunk in scored:
        path = chunk.get("path", "")
        if seen_paths.get(path, 0) >= 3 and score < 70:
            continue
        tier = chunk.get("material_tier", "support_context")
        if caps.get(tier) is not None and seen_tiers.get(tier, 0) >= caps[tier]:
            delayed.append(chunk)
            continue
        selected.append(chunk)
        seen_paths[path] = seen_paths.get(path, 0) + 1
        seen_tiers[tier] = seen_tiers.get(tier, 0) + 1
        if len(selected) >= top_k:
            break
    if len(selected) < top_k:
        for chunk in delayed:
            path = chunk.get("path", "")
            if seen_paths.get(path, 0) >= 3 and chunk.get("score", 0) < 70:
                continue
            selected.append(chunk)
            seen_paths[path] = seen_paths.get(path, 0) + 1
            if len(selected) >= top_k:
                break
    return selected, hits, keywords


def wiki_text(page: dict[str, Any]) -> str:
    parts = [
        page.get("id", ""),
        page.get("title", ""),
        page.get("kind", ""),
        page.get("status", ""),
        page.get("scope", ""),
        page.get("summary", ""),
        page.get("text", ""),
    ]
    parts.extend(page.get("aliases", []))
    parts.extend(page.get("tags", []))
    return "\n".join(str(part) for part in parts if part)


def score_wiki_page(
    page: dict[str, Any],
    query: str,
    keywords: list[str],
    entity_hits: list[dict[str, Any]],
    mode: str,
) -> int:
    status = page.get("status", "")
    if status in {"temporary", "deprecated"}:
        return 0
    text = wiki_text(page)
    score = 0
    relevant = False
    names = [page.get("title", ""), page.get("id", "")]
    names.extend(page.get("aliases", []))
    for name in [name for name in names if name]:
        if name in query:
            score += 50
            relevant = True
    for hit in entity_hits:
        if hit.get("id") == page.get("id"):
            score += 70
            relevant = True
        if hit.get("name") and hit["name"] in text:
            score += 18
            relevant = True
        for alias in hit.get("aliases", []):
            if alias and alias in text:
                score += 8
                relevant = True
    for keyword in keywords:
        if len(keyword) < 2:
            continue
        if keyword in text:
            score += 7 if len(keyword) > 3 else 4
            relevant = True
        if keyword in page.get("title", ""):
            score += 8
            relevant = True

    kind = page.get("kind", "")
    scope = page.get("scope", "")
    if kind == "guide" and scope != "methodology" and not any(name and name in query for name in names):
        return 0
    if not relevant:
        return 0

    if status in {"stable", "current_draft"}:
        score += 10
    elif status == "observing" and scope == "methodology":
        score += 6
    elif status == "reference":
        score += 4
    elif status in {"planned", "outline_draft"}:
        score += 8 if mode in {"brainstorm", "continuity"} else 1

    if kind in {"character", "location", "mechanism", "world_reference", "social_role"} and mode in {"scene", "dialogue", "continuity", "brainstorm"}:
        score += 8
    if kind in {"author_preference", "agent_memory", "guide"} and scope == "methodology":
        score += 10 if mode in {"scene", "dialogue", "brainstorm", "continuity", "style"} else 4
    if kind in {"plot_thread", "thread"}:
        score += 10 if mode in {"brainstorm", "continuity"} else 3

    if query and query in text:
        score += 25
    return score


def top_wiki_pages(
    wiki_index: dict[str, Any],
    query: str,
    mode: str,
    entity_hits: list[dict[str, Any]],
    keywords: list[str],
    top_k: int = 6,
) -> list[dict[str, Any]]:
    scored: list[tuple[int, dict[str, Any]]] = []
    for page in wiki_index.get("pages", []):
        score = score_wiki_page(page, query, keywords, entity_hits, mode)
        if score > 0:
            item = dict(page)
            item["score"] = score
            tier = classify_wiki_material(item)
            item["material_tier"] = tier
            item["material_tier_label"] = material_tier_label(tier)
            item["rank_score"] = score + MODE_TIER_SCORE_ADJUST.get(mode, {}).get(tier, 0)
            scored.append((score, item))
    scored.sort(
        key=lambda item: (
            -item[1].get("rank_score", item[0]),
            tier_sort_value(mode, item[1].get("material_tier", "support_context")),
            -item[0],
            CANON_STATUS_ORDER.get(item[1].get("status", ""), 99),
            item[1].get("path", ""),
        )
    )
    return [item for _, item in scored[:top_k]]


def expand_wiki_pages_by_links(
    wiki_index: dict[str, Any],
    hits: list[dict[str, Any]],
    *,
    max_extra: int = 4,
) -> list[dict[str, Any]]:
    if not hits or max_extra <= 0:
        return hits
    pages_by_id = {page.get("id"): page for page in wiki_index.get("pages", [])}
    existing = {page.get("id") for page in hits}
    scored: list[tuple[int, dict[str, Any]]] = []
    for link in wiki_index.get("links", []):
        source_id = link.get("source_id")
        target_id = link.get("target_id")
        if source_id not in existing or not target_id or target_id in existing:
            continue
        page = pages_by_id.get(target_id)
        if not page or page.get("status") in {"temporary", "deprecated"}:
            continue
        # 方法论页面按查询相关性召回；导航链接不应把整套偏好自动展开。
        if page.get("scope") == "methodology":
            continue
        source_score = next((hit.get("score", 0) for hit in hits if hit.get("id") == source_id), 0)
        item = dict(page)
        item["score"] = max(8, int(source_score * 0.45))
        item["linked_from"] = source_id
        tier = classify_wiki_material(item)
        item["material_tier"] = tier
        item["material_tier_label"] = material_tier_label(tier)
        item["rank_score"] = item["score"]
        scored.append((item["score"], item))
    scored.sort(key=lambda item: (-item[0], item[1].get("status", ""), item[1].get("path", "")))
    extras: list[dict[str, Any]] = []
    seen = set(existing)
    for _, item in scored:
        if item.get("id") in seen:
            continue
        seen.add(item.get("id"))
        extras.append(item)
        if len(extras) >= max_extra:
            break
    return hits + extras


def add_vector_supplements(chunks: list[dict[str, Any]], query: str, vector_k: int, mode: str = "scene") -> list[dict[str, Any]]:
    if vector_k <= 0:
        return chunks
    import vector_search

    selected = list(chunks)
    seen_ids = {chunk.get("id") or chunk.get("chunk_id") for chunk in selected}
    for hit in vector_search.search(query, vector_k):
        chunk_id = hit.get("chunk_id")
        if chunk_id in seen_ids:
            continue
        item = {
            "id": chunk_id,
            "path": hit.get("path"),
            "chunk_index": hit.get("chunk_index"),
            "title": hit.get("title"),
            "text": hit.get("text", ""),
            "tags": hit.get("tags", []),
            "entities": hit.get("entities", []),
            "score": int(hit.get("vector_score", 0) * 1000),
            "retrieval": "vector",
            "vector_score": hit.get("vector_score", 0),
        }
        item = annotate_chunk_material(item, mode)
        selected.append(item)
        seen_ids.add(chunk_id)
    return selected


def assertion_text(assertion: dict[str, Any]) -> str:
    parts = [
        assertion.get("assertion", ""),
        assertion.get("predicate", ""),
        assertion.get("canon_layer", ""),
        assertion.get("canon_status", ""),
        assertion.get("source_path", ""),
        assertion.get("subject", {}).get("name", ""),
    ]
    obj = assertion.get("object", {}).get("value")
    if isinstance(obj, (dict, list)):
        parts.append(json.dumps(obj, ensure_ascii=False, sort_keys=True))
    elif obj is not None:
        parts.append(str(obj))
    return "\n".join(part for part in parts if part)


def score_assertion(
    assertion: dict[str, Any],
    keywords: list[str],
    entity_hits: list[dict[str, Any]],
    mode: str
) -> int:
    status = assertion.get("canon_status", "")
    if status in {"temporary", "deprecated", "pending_confirmation"}:
        return 0

    score = 0
    subject = assertion.get("subject", {})
    subject_id = subject.get("id")
    subject_name = subject.get("name", "")
    query_entity_ids = {item.get("id") for item in entity_hits}
    if subject_id in query_entity_ids:
        score += 48
    linked_entity_ids = {item.get("id") for item in assertion.get("object_entities", [])}
    object_subject = assertion.get("object_subject") or {}
    if object_subject.get("id"):
        linked_entity_ids.add(object_subject.get("id"))
    score += 26 * len(linked_entity_ids & query_entity_ids)
    for hit in entity_hits:
        if hit.get("name") and hit["name"] in assertion_text(assertion):
            score += 12
        for alias in hit.get("aliases", []):
            if alias and alias in assertion_text(assertion):
                score += 8

    text = assertion_text(assertion)
    for keyword in keywords:
        if len(keyword) < 2:
            continue
        if keyword in text:
            score += 6 if len(keyword) > 3 else 4
        if keyword == subject_name:
            score += 10

    layer = assertion.get("canon_layer", "")
    if layer in MODE_CANON_LAYER_BOOSTS.get(mode, set()):
        score += 10

    if status == "stable":
        score += 10
    elif status == "current_draft":
        score += 8
    elif status == "outline_draft":
        score += 2 if mode in {"brainstorm", "continuity"} else 0
    elif status == "planned":
        score += 2 if mode == "brainstorm" else 0
    elif status == "reference":
        score += 3 if mode in {"style", "sync"} else 0

    return score


def top_canon_assertions(
    canon_relations: dict[str, Any],
    keywords: list[str],
    entity_hits: list[dict[str, Any]],
    mode: str,
    top_k: int = 8,
) -> list[dict[str, Any]]:
    scored: list[tuple[int, dict[str, Any]]] = []
    for assertion in canon_relations.get("assertions", []):
        score = score_assertion(assertion, keywords, entity_hits, mode)
        if score > 0:
            item = dict(assertion)
            item["score"] = score
            tier = classify_assertion_material(item)
            item["material_tier"] = tier
            item["material_tier_label"] = material_tier_label(tier)
            item["rank_score"] = score + MODE_TIER_SCORE_ADJUST.get(mode, {}).get(tier, 0)
            scored.append((int(item["rank_score"]), item))
    scored.sort(
        key=lambda item: (
            -item[0],
            tier_sort_value(mode, item[1].get("material_tier", "support_context")),
            -item[1].get("score", 0),
            CANON_STATUS_ORDER.get(item[1].get("canon_status", ""), 99),
            item[1].get("canon_layer", ""),
            item[1].get("source_path", ""),
            item[1].get("source_field", ""),
        )
    )

    selected: list[dict[str, Any]] = []
    seen_sources: dict[str, int] = {}
    for _, assertion in scored:
        source = assertion.get("source_path", "")
        if seen_sources.get(source, 0) >= 4 and assertion.get("score", 0) < 45:
            continue
        selected.append(assertion)
        seen_sources[source] = seen_sources.get(source, 0) + 1
        if len(selected) >= top_k:
            break
    return selected


def excerpt(text: str, limit: int = 850) -> str:
    clean = re.sub(r"\n{3,}", "\n\n", text.strip())
    if len(clean) <= limit:
        return clean
    cut = clean.rfind("\n", 0, limit)
    if cut < limit // 2:
        cut = limit
    return clean[:cut].rstrip() + "\n..."


def group_hits(entity_hits: list[dict[str, Any]]) -> dict[str, list[str]]:
    labels = {
        "characters": "人物",
        "factions": "势力",
        "locations": "地点",
        "terms": "术语"
    }
    grouped = {label: [] for label in labels.values()}
    for hit in entity_hits:
        label = labels.get(hit["group"], hit["group"])
        grouped.setdefault(label, []).append(f"{hit['name']}（命中：{hit['matched_alias']}）")
    return grouped


def build_prompt(query: str, mode: str) -> str:
    label = MODE_LABELS.get(mode, mode)
    return (
        f"请作为《西幻史诗》的创作助手 agent，处理下面的问题（内部检索提示：{label}）：\n\n"
        f"{query}\n\n"
        "把上下文包、已给设定和工具输出当作材料，而不是答案；"
        "优先读取 Wiki 正本命中的人可读页面，再核对关系断言和源文件；"
        "先读正典关系命中里的 stable/current_draft 边界，再把 planned/outline_draft 当作规划材料；"
        "先判断文本或请求想完成什么页面功能，再决定哪些材料真正改变判断；"
        "可以尊重大纲，也可以指出局部页面设计未必成立；"
        "生成或保留醒目细节时，要让它拥有足够的世界机制、材料来源、角色知识或后续意义；"
        "临时推演、诊断和样张不入知识库；作者明确确认后才同步正本并重建派生层。"
    )


def render_graph_section(graph_result: dict[str, Any] | None, limit_edges: int = 10) -> list[str]:
    lines: list[str] = []
    lines.append("## Relationship Graph")
    lines.append("- 图谱是从正本重建的派生层，只用于提示关系、出现、地点和知识状态；遇到冲突时回到来源文件判断。")
    if not graph_result:
        lines.append("- 未加载 story graph。")
        lines.append("")
        return lines

    nodes = graph_result.get("matched_nodes", [])
    edges = graph_result.get("expanded_edges", [])
    if not nodes:
        lines.append("- 未命中图谱节点；这不证明材料不存在。")
    else:
        lines.append("- 命中节点：")
        for node in nodes[:6]:
            aliases = "、".join(node.get("matched_aliases", [])) or "n/a"
            lines.append(
                f"  - {node.get('name')} `{node.get('id')}` "
                f"[{node.get('type')}/{node.get('node_status')}; {node.get('canon_status')}; authority={node.get('source_authority', 'derived_candidate')}] "
                f"命中={aliases}；来源：`{node.get('source_path')}`；字段：`{node.get('source_field')}`；confidence={node.get('confidence')}"
            )
    if not edges:
        lines.append("- 未扩展出关系边。")
    else:
        lines.append("- 扩展关系：")
        for edge in edges[:limit_edges]:
            excerpt = excerpt_text(edge.get("source_excerpt", ""), 120)
            scope = []
            if edge.get("volume") is not None:
                scope.append(f"volume={edge.get('volume')}")
            if edge.get("chapter") is not None:
                scope.append(f"chapter={edge.get('chapter')}")
            scope_text = "；".join(scope) if scope else "project"
            lines.append(
                f"  - hop{edge.get('hop')} {edge.get('subject_name')} --{edge.get('predicate')}--> {edge.get('object_name')} "
                f"[{edge.get('canon_status')}; authority={edge.get('source_authority', 'derived_candidate')}; edge_node_status={edge.get('node_status')}; confidence={edge.get('confidence')}] "
                f"范围：{scope_text}；来源：`{edge.get('source_path')}`；字段：`{edge.get('source_field')}`；摘录：{excerpt}"
            )
    issues = graph_result.get("ambiguous_matches", []) + graph_result.get("missing_or_ambiguous", [])
    if issues:
        lines.append("- 缺失或歧义：")
        for issue in issues[:5]:
            if isinstance(issue, dict):
                lines.append(f"  - 别名 `{issue.get('matched_alias')}` 同时命中：" + "、".join(issue.get("node_names", [])))
            else:
                lines.append(f"  - {issue}")
    lines.append("")
    return lines


def render_wiki_section(wiki_hits: list[dict[str, Any]]) -> list[str]:
    lines: list[str] = []
    lines.append("## Wiki 正本命中")
    lines.append("- Wiki 是作者可读知识层；状态仍然决定它是硬边界、当前稿连续性、参考机制还是方法论观察。")
    if not wiki_hits:
        lines.append("- 未命中 Wiki 页面。必要时回到旧知识卡、正文或大纲。")
        lines.append("")
        return lines
    for page in wiki_hits:
        boundary = ""
        if page.get("scope") == "methodology":
            boundary = "；非世界正典，只影响 agent 判断方式"
        elif page.get("status") in {"planned", "outline_draft"}:
            boundary = "；规划材料，不当作硬设定"
        elif page.get("status") == "reference":
            boundary = "；参考机制，需按场景适配"
        lines.append(
            f"- {page.get('title')} `{page.get('id')}` "
            f"[{page.get('kind')}; {page.get('status')}; {page.get('material_tier_label', material_tier_label(classify_wiki_material(page)))}; scope={page.get('scope')}; score={page.get('score')}{boundary}] "
            f"来源：`{page.get('path')}`"
        )
        if page.get("linked_from"):
            lines.append(f"  - 显式链接扩展自：`{page.get('linked_from')}`")
        summary = excerpt_text(page.get("summary") or page.get("text", ""), 220)
        if summary:
            lines.append(f"  - {summary}")
    lines.append("")
    return lines


def render_material_overview(
    chunks: list[dict[str, Any]],
    wiki_hits: list[dict[str, Any]],
    canon_hits: list[dict[str, Any]],
    mode: str,
) -> list[str]:
    lines: list[str] = []
    lines.append("## 材料分层摘要")
    lines.append("- 召回顺序服务当前创作判断：先看当前页面与现稿状态、强边界和可变空间，再看规划材料。大纲不会被隐藏，但不会自动成为答案。")
    counts: dict[str, dict[str, int]] = {
        tier: {"chunks": 0, "wiki": 0, "relations": 0}
        for tier in DEFAULT_TIER_ORDER
    }
    for chunk in chunks:
        counts.setdefault(chunk.get("material_tier", "support_context"), {"chunks": 0, "wiki": 0, "relations": 0})["chunks"] += 1
    for page in wiki_hits:
        counts.setdefault(page.get("material_tier", classify_wiki_material(page)), {"chunks": 0, "wiki": 0, "relations": 0})["wiki"] += 1
    for assertion in canon_hits:
        counts.setdefault(assertion.get("material_tier", classify_assertion_material(assertion)), {"chunks": 0, "wiki": 0, "relations": 0})["relations"] += 1

    any_count = False
    for tier in tier_order(mode):
        count = counts.get(tier, {"chunks": 0, "wiki": 0, "relations": 0})
        total = count["chunks"] + count["wiki"] + count["relations"]
        if not total:
            continue
        any_count = True
        lines.append(
            f"- {material_tier_label(tier)}：正文/索引片段 {count['chunks']}，Wiki {count['wiki']}，关系断言 {count['relations']}。{material_tier_note(tier)}"
        )
    if not any_count:
        lines.append("- 当前没有足够材料可分层。")
    lines.append("")
    return lines


def excerpt_text(value: Any, limit: int = 120) -> str:
    if isinstance(value, (dict, list)):
        text = json.dumps(value, ensure_ascii=False, sort_keys=True)
    elif value is None:
        text = ""
    else:
        text = str(value)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def render_pack(
    query: str,
    mode: str,
    chunks: list[dict[str, Any]],
    wiki_hits: list[dict[str, Any]],
    canon_hits: list[dict[str, Any]],
    entity_hits: list[dict[str, Any]],
    keywords: list[str],
    index: dict[str, Any],
    graph_result: dict[str, Any] | None = None,
) -> str:
    grouped = group_hits(entity_hits)
    lines: list[str] = []
    lines.append(f"# 场景上下文包：{query}")
    lines.append("")
    lines.append(f"- 模式：{MODE_LABELS.get(mode, mode)}")
    lines.append(f"- 生成时间：{datetime.now().isoformat(timespec='seconds')}")
    lines.append(f"- 索引版本：{index.get('built_at', 'unknown')}")
    lines.append("")
    lines.append("## 实体命中")
    for group, values in grouped.items():
        if values:
            lines.append(f"- {group}：" + "、".join(values))
    if not entity_hits:
        lines.append("- 未命中实体词典，请考虑补充 `novel_assistant/knowledge_base/entities.json`。")
    lines.append("")
    lines.extend(render_material_overview(chunks, wiki_hits, canon_hits, mode))
    lines.extend(render_wiki_section(wiki_hits))
    lines.append("## 正典关系命中")
    if not canon_hits:
        lines.append("- 未命中关系断言。必要时回到源文件直接判断，不要用缺失命中证明不存在。")
    for item in canon_hits:
        scope = item.get("scope", {})
        scope_bits = []
        for key in ("volume", "chapter", "title", "applies_to"):
            if scope.get(key) is not None:
                scope_bits.append(f"{key}={scope.get(key)}")
        scope_text = "；".join(scope_bits) if scope_bits else "project"
        linked = []
        if item.get("object_subject"):
            linked.append(item["object_subject"].get("name", ""))
        linked.extend(hit.get("name", "") for hit in item.get("object_entities", []))
        linked_text = ""
        linked = [name for name in dict.fromkeys(linked) if name]
        if linked:
            linked_text = "；关联：" + "、".join(linked[:8])
        lines.append(
            f"- [{item.get('canon_status')}/{item.get('canon_layer')}/{item.get('material_tier_label', material_tier_label(classify_assertion_material(item)))}] "
            f"{item.get('assertion')} "
            f"（来源：`{item.get('source_path')}`；字段：`{item.get('source_field')}`；范围：{scope_text}{linked_text}）"
        )
    lines.append("")
    lines.extend(render_graph_section(graph_result))
    lines.append("## 检索关键词")
    lines.append("、".join(keywords[:36]) if keywords else "无")
    lines.append("")
    lines.append("## 材料阅读提醒")
    lines.append("- `stable` 是强边界，`current_draft` 是当前稿连续性，`outline_draft/planned` 是规划材料，不把规划当硬设定。")
    lines.append("- Relationship Graph 是派生索引；它能提示关系和知识状态，但不能替代来源文件的 canon_status 判断。")
    lines.append("- 按当前页面位置判断角色知识、读者知识和作者后台信息，不把后续材料直接塞进角色行为或台词。")
    lines.append("- 大纲与知识库提供边界和意图，但局部页面仍需要自己的压力、因果、声口和节奏。")
    lines.append("- 醒目的新增物件、符号、习俗、流程或历史感细节需要真实存在理由；否则先降调、替换或删除。")
    lines.append("- 新增事实只是一种工作假设，除非作者明确确认，否则不进入正典；样张独有细节尤其不能自动入库。")
    lines.append("")
    lines.append("## 召回上下文")
    if not chunks:
        lines.append("未检索到上下文。")
    grouped_chunks: dict[str, list[dict[str, Any]]] = {}
    for chunk in chunks:
        grouped_chunks.setdefault(chunk.get("material_tier", "support_context"), []).append(chunk)
    index_number = 0
    for tier in tier_order(mode):
        tier_chunks = grouped_chunks.get(tier, [])
        if not tier_chunks:
            continue
        lines.append("")
        lines.append(f"### {material_tier_label(tier)}")
        lines.append(f"- {material_tier_note(tier)}")
        if tier == "planning_material":
            lines.append("- 使用提醒：把它当作方向和可能的后续空间，不要让它倒推出当前场景必须悬疑化、角色必须提前知道、或正文必须按规划补齐。")
        for chunk in tier_chunks:
            index_number += 1
            lines.append("")
            lines.append(f"#### {index_number}. {chunk.get('title', Path(chunk.get('path', '')).stem)}")
            lines.append(f"- 来源：`{chunk.get('path')}`")
            lines.append(f"- 材料地位：{chunk.get('material_tier_label', material_tier_label(tier))}；score={chunk.get('score')}；rank={chunk.get('rank_score', chunk.get('score'))}")
            tags = chunk.get("tags", [])
            if tags:
                lines.append("- 标签：" + "、".join(tags[:12]))
            if chunk.get("retrieval") == "vector":
                lines.append(f"- 召回：向量补充（score={chunk.get('vector_score')}）")
            entities = chunk.get("entities", [])
            if entities:
                entity_text = "、".join(f"{item['name']}({item['alias']})" for item in entities[:12])
                lines.append("- 片段实体：" + entity_text)
            lines.append("")
            lines.append("```text")
            lines.append(excerpt(chunk.get("text", "")))
            lines.append("```")
    lines.append("")
    lines.append("## 给 Agent 的准备提示")
    lines.append("")
    lines.append("```text")
    lines.append(build_prompt(query, mode))
    lines.append("```")
    lines.append("")
    lines.append("## 使用边界")
    lines.append("这个上下文包只提供材料。回答时仍需要由 agent 判断页面功能、有效反证、可写方向、历史或物质机制、连续性风险和样张临时边界。不要把本包中的召回顺序、模式标签或片段选择当成结论。")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a scene context pack.")
    parser.add_argument("query", help="写作或审查问题")
    parser.add_argument("--mode", default="scene", choices=sorted(MODE_LABELS), help="上下文包模式")
    parser.add_argument("--top-k", type=int, default=None, help="召回片段数")
    parser.add_argument("--use-vector", action="store_true", help="Add local vector-cache supplements after relation and keyword recall.")
    parser.add_argument("--vector-k", type=int, default=4, help="Number of vector supplements to add when --use-vector is enabled.")
    tool_utils.add_common_report_args(
        parser,
        markdown_default=None,
        json_default=None,
        include_json_output=True,
        include_force_rebuild=True,
    )
    args = parser.parse_args()

    if args.force_rebuild:
        import rebuild_all

        rebuild_all.main()

    config = load_json(CONFIG_PATH)
    index = ensure_index(config)
    wiki_index = ensure_wiki_index(config)
    canon_relations = ensure_canon_relations(config)
    ensure_story_graph(config)
    top_k = args.top_k or int(config.get("top_k", 14))
    chunks, hits, keywords = top_chunks(index, args.query, args.mode, top_k)
    wiki_hits = top_wiki_pages(wiki_index, args.query, args.mode, hits, keywords)
    wiki_hits = expand_wiki_pages_by_links(wiki_index, wiki_hits)
    if args.use_vector:
        chunks = add_vector_supplements(chunks, args.query, args.vector_k, args.mode)
    canon_hits = top_canon_assertions(canon_relations, keywords, hits, args.mode)
    import story_graph_query

    graph_result = story_graph_query.query_graph(args.query, max_nodes=6, max_edges=12, hops=2)
    markdown = render_pack(args.query, args.mode, chunks, wiki_hits, canon_hits, hits, keywords, index, graph_result)

    output = tool_utils.resolve_output_path(args.output, ROOT / config["context_output_dir"] / "last_context_pack.md")
    metadata = {
        "schema_version": "0.1",
        "query": args.query,
        "mode": args.mode,
        "markdown_output": tool_utils.display_path(output),
        "index_built_at": index.get("built_at"),
        "chunks": len(chunks),
        "wiki_hits": len(wiki_hits),
        "canon_hits": len(canon_hits),
    }
    if args.no_write:
        print(markdown)
    else:
        tool_utils.write_text_if_allowed(output, markdown)
        print(f"context pack -> {output}")
    tool_utils.write_json_if_allowed(tool_utils.resolve_output_path(args.json_output), metadata, no_write=args.no_write)


if __name__ == "__main__":
    main()

