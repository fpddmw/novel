from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit, urlunsplit


ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = Path(__file__).with_name("config.json")
GENERATED_NOTICE = "本文件由 Wiki 导出生成，是阅读视图，不是正本。请回到 `novel_assistant/knowledge_base/wiki/` 维护内容。"
PROJECTION_STATUSES = {"stable", "current_draft", "planned", "outline_draft", "reference"}
PROJECTION_EXCLUDED_STATUSES = {"deprecated", "pending_confirmation", "temporary", "observing"}
PROJECTION_GROUPS = {
    "character_index": ("Wiki 人物", {"character", "character_group", "person"}),
    "world_reference": (
        "Wiki 世界规则与物件",
        {"mechanism", "world_reference", "practice", "term", "object", "artifact", "secret_object"},
    ),
    "volume_01_reference": (
        "Wiki 势力、地点与制度", {"faction", "location", "institution", "social_role"},
    ),
    "open_threads": ("Wiki 剧情线与事件", {"plot_thread", "thread", "event", "plot_device"}),
}
UNCONFIRMED_PARAGRAPH = re.compile(
    r"pending_confirmation|待确认方案|待确认设计|尚待作者确认|配席提案|工作提案"
)
UNCONFIRMED_NOTICE = "（本段含明确标注的待确认提案，阅读版暂不收录；原文保留在本条 Wiki 来源中。）"
MARKDOWN_LINK = re.compile(
    r"(?P<prefix>!?\[[^\]\n]*\]\()"
    r"(?P<target><[^>\n]+>|[^\s)\n]+)"
    r"(?P<suffix>(?:[ \t]+(?:\"[^\"\n]*\"|'[^'\n]*'|\([^ )\n]*\)))?\))"
)
PACK_NOTICE = "本文件是临时创作协作包，用于剧情讨论、细纲动作层设计或外部 AI 写作协作；不是正本，不得自动进入 Wiki 或检索真相。"
MANAGED_BLOCK_PATTERN = re.compile(
    r"<!--\s*wiki:begin\s+([A-Za-z0-9_\-]+)\s*-->(.*?)<!--\s*wiki:end\s+\1\s*-->",
    re.DOTALL,
)

PACK_TYPE_MODE = {
    "scene": "scene",
    "plot": "brainstorm",
    "external_ai": "scene",
}

PACK_TYPE_TITLES = {
    "scene": "场景细纲动作包",
    "plot": "剧情/大纲讨论包",
    "external_ai": "外部 AI 创作包",
}

ACTION_OUTLINE_GUIDANCE = [
    "默认目标是细纲动作层，不是抽象大纲，也不是最终正文。",
    "每个可写单位应说明：谁先行动、他想让这件事看起来像什么、实际在躲什么或试探什么、与什么现实对象/社会压力发生交互、给下一轮留下什么后果。",
    "可以写到“他把信拿出来，本来想装得随意，但信纸已经被反复折过”这种粒度；不要停在“他炫耀后暴露不安”这种抽象 beat。",
]

LINKED_EXPORT_KINDS = {
    "character",
    "location",
    "faction",
    "institution",
    "social_role",
    "mechanism",
    "world_reference",
    "practice",
}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def normalize_path(value: str) -> str:
    return value.replace("\\", "/").strip("/")


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def display_path(path: Path) -> str:
    try:
        return rel(path)
    except ValueError:
        return str(path)


def load_wiki() -> dict[str, Any]:
    import build_wiki_index

    return build_wiki_index.load_or_build(load_json(CONFIG_PATH))


def page_map(wiki: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {page["id"]: page for page in wiki.get("pages", [])}


def non_meta(page: dict[str, Any]) -> bool:
    return page.get("scope") != "methodology" and page.get("kind") not in {"agent_memory", "author_preference", "guide"}


def clean_excerpt(text: str, limit: int = 360) -> str:
    text = re.sub(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|([^\]]+))?\]\]", lambda m: m.group(2) or m.group(1), text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def section_after_heading(text: str, heading: str, limit: int = 520) -> str:
    lines = text.splitlines()
    start = None
    current_level = 0
    for index, line in enumerate(lines):
        match = re.match(r"^(#{2,4})\s+(.+?)\s*$", line)
        if match and match.group(2).strip() == heading:
            start = index + 1
            current_level = len(match.group(1))
            break
    if start is None:
        return ""
    collected: list[str] = []
    for line in lines[start:]:
        match = re.match(r"^(#{1,4})\s+(.+?)\s*$", line)
        if match and len(match.group(1)) <= current_level:
            break
        collected.append(line)
    return clean_excerpt("\n".join(collected), limit)


def relative_link(target: str, source_path: Path, output_path: Path) -> str:
    """Keep local links attached to their source after merging pages."""
    target = target.strip("<>")
    url = urlsplit(target)
    if url.scheme or url.netloc or target.startswith(("/", "\\")):
        return target
    destination = (source_path.parent / unquote(url.path)).resolve() if url.path else source_path.resolve()
    relative = Path(os.path.relpath(destination, output_path.parent)).as_posix()
    return urlunsplit(("", "", relative, url.query, url.fragment))


def rewrite_relative_links(text: str, source_path: Path, output_path: Path) -> str:
    def replace(match: re.Match[str]) -> str:
        target = relative_link(match["target"], source_path, output_path)
        return f'{match["prefix"]}<{target}>{match["suffix"]}'

    # Code examples remain literal, including examples of Markdown links.
    pieces = re.split(r"(`{3,}[\s\S]*?`{3,}|~{3,}[\s\S]*?~{3,}|`[^`\n]*`)", text)
    return "".join(piece if index % 2 else MARKDOWN_LINK.sub(replace, piece)
                   for index, piece in enumerate(pieces))


def projection_body(text: str) -> str:
    """Omit explicitly labelled candidate paragraphs without rewriting Wiki."""
    return "\n\n".join(
        UNCONFIRMED_NOTICE if UNCONFIRMED_PARAGRAPH.search(paragraph) else paragraph
        for paragraph in re.split(r"\n[ \t]*\n", text)
    )


def page_line(
    page: dict[str, Any], *, include_sections: bool = False, output_path: Path | None = None,
) -> list[str]:
    aliases = "、".join(page.get("aliases", [])[:6]) or "无"
    source_path = ROOT / page.get("path", "")
    source = f"`{page.get('path')}`"
    if output_path is not None:
        source_link = relative_link("", source_path, output_path)
        source = f"[{page.get('path')}](<{source_link}>)"
    lines = [
        f"## {page.get('title')}",
        "",
        f"- id: `{page.get('id')}`",
        f"- 类型/状态/范围：`{page.get('kind')}` / `{page.get('status')}` / `{page.get('scope')}`",
        f"- 别名：{aliases}",
        f"- Wiki 来源：{source}",
        "",
    ]
    if include_sections:
        body = page.get("text", "").strip()
        if output_path is not None:
            body = projection_body(body)
        body = re.sub(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|([^\]]+))?\]\]", lambda m: m.group(2) or m.group(1), body)
        if output_path is not None:
            body = rewrite_relative_links(body, source_path, output_path)
        body_lines = body.splitlines()
        if body_lines and re.match(r"^#\s+", body_lines[0]):
            body_lines = body_lines[1:]
        body = "\n".join(body_lines).strip()
        body = re.sub(r"^(#{2,5})\s+", lambda m: "#" + m.group(1) + " ", body, flags=re.MULTILINE)
        if body:
            lines.extend([body, ""])
    else:
        lines.extend([page.get("summary") or clean_excerpt(page.get("text", "")), ""])
    return lines


def render_document(
    title: str, pages: list[dict[str, Any]], *, include_sections: bool = False,
    output_path: Path | None = None,
) -> str:
    lines = [
        f"# {title}",
        "",
        f"- generated_at: {datetime.now().isoformat(timespec='seconds')}",
        f"- boundary: {GENERATED_NOTICE}",
        "",
    ]
    if output_path is not None:
        lines.extend([
            "已采用的规划保留原有状态；待确认、临时、废弃条目及明确标注的候选段落不收入本阅读版。",
            "",
        ])
    if not pages:
        lines.append("暂无可导出页面。")
    for page in pages:
        lines.extend(page_line(page, include_sections=include_sections, output_path=output_path))
    return "\n".join(lines).rstrip() + "\n"


def projection_outputs(config: dict[str, Any]) -> dict[str, str]:
    return config.get(
        "wiki_projection_outputs",
        {
            "character_index": "设定集/01_人物.md",
            "world_reference": "设定集/02_世界规则与物件.md",
            "volume_01_reference": "设定集/03_势力地点与制度.md",
            "open_threads": "设定集/04_剧情线与事件.md",
        },
    )


def write_output(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8-sig")


def stable_hash(value: str) -> str:
    return hashlib.sha1(value.encode("utf-8")).hexdigest()[:10]


def default_pack_path(config: dict[str, Any], pack_type: str, query: str) -> Path:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    digest = stable_hash(f"{pack_type}:{query}")
    output_dir = ROOT / normalize_path(config.get("context_output_dir", "novel_assistant/context_packs/generated"))
    return output_dir / f"wiki_{pack_type}_pack_{timestamp}_{digest}.md"


def short_text(value: Any, limit: int = 180) -> str:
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


def context_pack_module():
    import context_pack

    return context_pack


def story_graph_module():
    import story_graph_query

    return story_graph_query


def linked_wiki_extra_limit(pack_type: str) -> int:
    if pack_type == "external_ai":
        return 2
    if pack_type == "plot":
        return 3
    return 2


def filter_linked_wiki_extras(wiki_hits: list[dict[str, Any]], pack_type: str) -> list[dict[str, Any]]:
    filtered: list[dict[str, Any]] = []
    for page in wiki_hits:
        if not page.get("linked_from"):
            filtered.append(page)
            continue
        if page.get("status") in {"planned", "outline_draft", "temporary", "deprecated"}:
            continue
        if page.get("kind") not in LINKED_EXPORT_KINDS:
            continue
        if pack_type == "external_ai" and page.get("material_tier") == "planning_material":
            continue
        filtered.append(page)
    return filtered


def gather_pack_materials(
    query: str,
    *,
    pack_type: str,
    top_k: int,
    wiki_k: int,
    canon_k: int,
    use_vector: bool,
    vector_k: int,
    force_rebuild: bool,
) -> dict[str, Any]:
    if force_rebuild:
        import rebuild_all

        rebuild_all.main()

    config = load_json(CONFIG_PATH)
    cp = context_pack_module()
    mode = PACK_TYPE_MODE[pack_type]
    index = cp.ensure_index(config)
    wiki_index = cp.ensure_wiki_index(config)
    canon_relations = cp.ensure_canon_relations(config)
    cp.ensure_story_graph(config)
    chunks, entity_hits, keywords = cp.top_chunks(index, query, mode, top_k)
    wiki_hits = cp.top_wiki_pages(wiki_index, query, mode, entity_hits, keywords, top_k=wiki_k)
    wiki_hits = cp.expand_wiki_pages_by_links(wiki_index, wiki_hits, max_extra=linked_wiki_extra_limit(pack_type))
    wiki_hits = filter_linked_wiki_extras(wiki_hits, pack_type)
    if use_vector:
        chunks = cp.add_vector_supplements(chunks, query, vector_k, mode)
    canon_hits = cp.top_canon_assertions(canon_relations, keywords, entity_hits, mode, top_k=canon_k)
    graph_result = story_graph_module().query_graph(query, max_nodes=6, max_edges=12, hops=2)
    return {
        "config": config,
        "mode": mode,
        "index": index,
        "chunks": chunks,
        "entity_hits": entity_hits,
        "keywords": keywords,
        "wiki_hits": wiki_hits,
        "canon_hits": canon_hits,
        "graph_result": graph_result,
    }


def render_pack_entities(entity_hits: list[dict[str, Any]]) -> list[str]:
    if not entity_hits:
        return ["- 未命中实体词典；必要时手动补充人物、地点、机构或物件。", ""]
    labels = {
        "characters": "人物",
        "factions": "势力",
        "locations": "地点",
        "terms": "术语/物件/机制",
    }
    grouped: dict[str, list[str]] = {}
    for hit in entity_hits:
        label = labels.get(hit.get("group"), hit.get("group", "其它"))
        grouped.setdefault(label, []).append(f"{hit.get('name')}（命中：{hit.get('matched_alias')}）")
    lines: list[str] = []
    for label, values in grouped.items():
        lines.append(f"- {label}：" + "、".join(values))
    lines.append("")
    return lines


def render_pack_wiki(wiki_hits: list[dict[str, Any]], *, limit: int = 260) -> list[str]:
    lines = ["## Wiki 命中"]
    lines.append("- 这些是源 Wiki 页面摘要。使用时仍要看状态：stable/current_draft 是边界，planned/outline_draft 是材料。")
    if not wiki_hits:
        lines.extend(["- 未命中 Wiki 页面。", ""])
        return lines
    for page in wiki_hits:
        status = page.get("status", "")
        tier = page.get("material_tier_label", "")
        linked = f"；扩展自 `{page.get('linked_from')}`" if page.get("linked_from") else ""
        lines.append(
            f"- **{page.get('title')}** `{page.get('id')}` [{page.get('kind')}/{status}/{page.get('scope')}; {tier}; score={page.get('score')}]"
            f" 来源：`{page.get('path')}`{linked}"
        )
        summary = short_text(page.get("summary") or page.get("text", ""), limit)
        if summary:
            lines.append(f"  - {summary}")
    lines.append("")
    return lines


def render_pack_relations(canon_hits: list[dict[str, Any]]) -> list[str]:
    lines = ["## 关系与硬边界"]
    if not canon_hits:
        lines.extend(["- 未命中关系断言；这不证明材料不存在。", ""])
        return lines
    for item in canon_hits:
        scope = item.get("scope", {})
        scope_bits = []
        for key in ("volume", "chapter", "title", "applies_to"):
            if scope.get(key) is not None:
                scope_bits.append(f"{key}={scope.get(key)}")
        scope_text = "；".join(scope_bits) if scope_bits else "project"
        lines.append(
            f"- [{item.get('canon_status')}/{item.get('canon_layer')}] {item.get('assertion')} "
            f"（来源：`{item.get('source_path')}`；字段：`{item.get('source_field')}`；范围：{scope_text}）"
        )
    lines.append("")
    return lines


def render_pack_graph(graph_result: dict[str, Any] | None) -> list[str]:
    lines = ["## 图谱提示"]
    lines.append("- 图谱是派生层，只提示关系和出现，不替代源文件。")
    if not graph_result:
        lines.extend(["- 未加载图谱。", ""])
        return lines
    nodes = graph_result.get("matched_nodes", [])
    edges = graph_result.get("expanded_edges", [])
    if nodes:
        lines.append("- 命中节点：")
        for node in nodes[:6]:
            lines.append(
                f"  - {node.get('name')} `{node.get('id')}` [{node.get('type')}/{node.get('canon_status')}; confidence={node.get('confidence')}] 来源：`{node.get('source_path')}`"
            )
    if edges:
        lines.append("- 相关边：")
        for edge in edges[:8]:
            lines.append(
                f"  - {edge.get('subject_name')} --{edge.get('predicate')}--> {edge.get('object_name')} "
                f"[{edge.get('canon_status')}; confidence={edge.get('confidence')}] 来源：`{edge.get('source_path')}`；摘录：{short_text(edge.get('source_excerpt', ''), 120)}"
            )
    if not nodes and not edges:
        lines.append("- 未命中图谱节点或关系边。")
    lines.append("")
    return lines


def render_pack_chunks(chunks: list[dict[str, Any]], *, mode: str, max_per_tier: int = 3) -> list[str]:
    cp = context_pack_module()
    lines = ["## 召回材料摘录"]
    if not chunks:
        lines.extend(["- 未召回正文/知识库片段。", ""])
        return lines
    grouped: dict[str, list[dict[str, Any]]] = {}
    for chunk in chunks:
        grouped.setdefault(chunk.get("material_tier", "support_context"), []).append(chunk)
    for tier in cp.tier_order(mode):
        tier_chunks = grouped.get(tier, [])
        if not tier_chunks:
            continue
        lines.append(f"### {cp.material_tier_label(tier)}")
        lines.append(f"- {cp.material_tier_note(tier)}")
        for chunk in tier_chunks[:max_per_tier]:
            lines.append("")
            lines.append(f"#### {chunk.get('title', Path(chunk.get('path', '')).stem)}")
            lines.append(f"- 来源：`{chunk.get('path')}`；score={chunk.get('score')}；rank={chunk.get('rank_score', chunk.get('score'))}")
            lines.append("")
            lines.append("```text")
            lines.append(cp.excerpt(chunk.get("text", ""), 520))
            lines.append("```")
        lines.append("")
    return lines


def pack_task_section(pack_type: str, query: str) -> list[str]:
    lines = ["## 使用任务"]
    if pack_type == "plot":
        lines.extend(
            [
                "- 目标：用于剧情讨论或大纲深化，不直接生成长正文。",
                "- 产物建议：给出 1-2 个成熟方向；每个方向必须说明因果、人物选择/回避、代价、后续空间，并落到下一步细纲动作层。",
                "- 禁止：罗列大量点子、直接写整章长纲、用设定机制替代人物处境。",
            ]
        )
    elif pack_type == "external_ai":
        lines.extend(
            [
                "- 目标：交给外部网页 AI 进行正文、对白草演或场景扩展。",
                "- 产物建议：优先按细纲动作层展开，再写正文；如果生成正文，应保留人物行动、回避、现实交互和后果。",
                "- 禁止：擅自改 canon、提前揭露秘密、把机制/历史资料写成讲解、用机锋对白代替行动。",
            ]
        )
    else:
        lines.extend(
            [
                "- 目标：用于当前场景的细纲动作层设计。",
                "- 产物建议：把场景推进拆成若干动作单位，每个单位说明行动、表面意图、真实回避/试探、现实交互和后果。",
                "- 禁止：停在抽象 beat，或直接跳到整段润色正文。",
            ]
        )
    lines.append(f"- 原始问题：{query}")
    lines.append("")
    return lines


def render_action_outline_section() -> list[str]:
    lines = ["## 细纲动作层标准"]
    for item in ACTION_OUTLINE_GUIDANCE:
        lines.append(f"- {item}")
    lines.extend(
        [
            "",
            "建议格式：",
            "",
            "```text",
            "动作单位：",
            "人物表面动作：",
            "真实动机/回避：",
            "现实交互对象：",
            "信息或关系变化：",
            "下一轮压力：",
            "```",
            "",
        ]
    )
    return lines


def render_forbidden_section(pack_type: str) -> list[str]:
    lines = ["## 禁止导入/谨慎处理"]
    lines.extend(
        [
            "- 不把 planned/outline_draft 当硬设定。",
            "- 不把本包生成的新细节自动写入正典。",
            "- 不用心理解释修补无效对白；无效动作单位应推翻重做。",
            "- 不让历史、制度、魔法机制抢走人物场景主轴。",
        ]
    )
    if pack_type == "external_ai":
        lines.extend(
            [
                "- 外部 AI 不应自行扩大章节范围；如果需要扩展，先返回可选方向。",
                "- 外部 AI 不应新增重设定名词、家族、机构或神秘物件，除非明确标为临时草稿。",
            ]
        )
    lines.append("")
    return lines


def render_export_pack(query: str, pack_type: str, materials: dict[str, Any]) -> str:
    title = PACK_TYPE_TITLES[pack_type]
    lines: list[str] = [
        f"# {title}",
        "",
        f"- query: {query}",
        f"- pack_type: `{pack_type}`",
        f"- generated_at: {datetime.now().isoformat(timespec='seconds')}",
        f"- boundary: {PACK_NOTICE}",
        "",
    ]
    lines.extend(pack_task_section(pack_type, query))
    lines.extend(render_action_outline_section())
    lines.append("## 实体命中")
    lines.extend(render_pack_entities(materials["entity_hits"]))
    lines.extend(render_pack_wiki(materials["wiki_hits"]))
    lines.extend(render_pack_relations(materials["canon_hits"]))
    lines.extend(render_pack_graph(materials["graph_result"]))
    lines.extend(render_pack_chunks(materials["chunks"], mode=materials["mode"]))
    lines.extend(render_forbidden_section(pack_type))
    lines.append("## 给外部协作者的结束要求")
    if pack_type == "plot":
        lines.append("- 请先给剧情判断，再给 1-2 个可继续深化的细纲动作单位；不要输出长篇正文。")
    elif pack_type == "external_ai":
        lines.append("- 请严格遵守本包边界。若写正文，先列出你采用的细纲动作单位，再给正文。")
    else:
        lines.append("- 请输出细纲动作层，不要停在抽象主题，也不要直接替换成完整正文。")
    lines.append("- 若需要新增事实，请标注为临时草稿，不要宣称为 canon。")
    lines.append("")
    return "\n".join(lines)


def read_projection_wiki(config: dict[str, Any]) -> dict[str, Any]:
    """Read source pages directly; --check must not update derived caches."""
    import build_wiki_index

    wiki_root = ROOT / normalize_path(config.get("wiki_root", build_wiki_index.DEFAULT_WIKI_ROOT))
    pages, errors = [], []
    for path in build_wiki_index.iter_wiki_files(config):
        page, page_errors = build_wiki_index.page_from_file(path, wiki_root)
        errors.extend(page_errors)
        if page:
            pages.append(page)
    return {"pages": pages, "errors": errors}


def projection_documents(config: dict[str, Any], wiki: dict[str, Any]) -> dict[str, str]:
    if wiki.get("errors"):
        raise ValueError("Wiki export stopped: " + "; ".join(wiki["errors"]))
    pages = []
    supported_kinds = set().union(*(kinds for _, kinds in PROJECTION_GROUPS.values()))
    for page in wiki.get("pages", []):
        if not non_meta(page) or page.get("status") in PROJECTION_EXCLUDED_STATUSES:
            continue
        if page.get("status") not in PROJECTION_STATUSES:
            raise ValueError(f"Unknown Wiki status for export: {page.get('id')} / {page.get('status')}")
        if page.get("kind") not in supported_kinds:
            raise ValueError(f"Unmapped Wiki kind for export: {page.get('id')} / {page.get('kind')}")
        pages.append(page)
    outputs = projection_outputs(config)
    documents = {}
    for key, (title, kinds) in PROJECTION_GROUPS.items():
        group = sorted(
            (page for page in pages if page.get("kind") in kinds),
            key=lambda page: (page.get("kind", ""), page.get("title", "")),
        )
        path = ROOT / normalize_path(outputs[key])
        documents[key] = render_document(title, group, include_sections=True, output_path=path)
    return documents


def projection_content(text: str) -> str:
    return re.sub(r"^- generated_at:.*\n", "", text, flags=re.MULTILINE).strip()


def export_all(*, wiki: dict[str, Any] | None = None, check: bool = False) -> dict[str, Any]:
    config = load_json(CONFIG_PATH)
    wiki = read_projection_wiki(config) if wiki is None else wiki
    documents = projection_documents(config, wiki)
    outputs = projection_outputs(config)
    written: dict[str, str] = {}
    unchanged: dict[str, str] = {}
    stale: dict[str, str] = {}
    for key, document in documents.items():
        path = ROOT / normalize_path(outputs[key])
        current = path.read_text(encoding="utf-8-sig") if path.exists() else None
        if current is not None and projection_content(current) == projection_content(document):
            unchanged[key] = rel(path)
        elif check:
            stale[key] = rel(path)
        else:
            write_output(path, document)
            written[key] = rel(path)
    return {"written": written, "unchanged": unchanged, "stale": stale}


def render_block(page: dict[str, Any]) -> str:
    body = "\n".join(page_line(page, include_sections=True)).rstrip()
    return f"<!-- wiki:begin {page['id']} -->\n{body}\n<!-- wiki:end {page['id']} -->"


def command_export(args: argparse.Namespace) -> int:
    result = export_all(check=args.check)
    print(json.dumps({**result, "boundary": GENERATED_NOTICE}, ensure_ascii=False, indent=2))
    return 1 if result["stale"] else 0


def command_export_pack(args: argparse.Namespace) -> int:
    materials = gather_pack_materials(
        args.query,
        pack_type=args.pack_type,
        top_k=args.top_k,
        wiki_k=args.wiki_k,
        canon_k=args.canon_k,
        use_vector=args.use_vector,
        vector_k=args.vector_k,
        force_rebuild=args.force_rebuild,
    )
    markdown = render_export_pack(args.query, args.pack_type, materials)
    output = Path(args.output) if args.output else default_pack_path(materials["config"], args.pack_type, args.query)
    output = output if output.is_absolute() else ROOT / normalize_path(str(output))
    metadata = {
        "schema_version": "0.1",
        "query": args.query,
        "pack_type": args.pack_type,
        "mode": materials["mode"],
        "markdown_output": display_path(output),
        "chunks": len(materials["chunks"]),
        "wiki_hits": len(materials["wiki_hits"]),
        "canon_hits": len(materials["canon_hits"]),
        "entity_hits": len(materials["entity_hits"]),
        "boundary": PACK_NOTICE,
    }
    if args.no_write:
        print(markdown)
        return 0
    write_output(output, markdown)
    json_output = None
    if args.json_output:
        json_output = Path(args.json_output)
        json_output = json_output if json_output.is_absolute() else ROOT / normalize_path(str(json_output))
    else:
        json_output = output.with_suffix(".json")
    write_output(json_output, json.dumps(metadata, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"written": display_path(output), "json": display_path(json_output), **metadata}, ensure_ascii=False, indent=2))
    return 0


def command_block(args: argparse.Namespace) -> int:
    wiki = load_wiki()
    pages = page_map(wiki)
    if args.page_id not in pages:
        raise SystemExit(f"unknown Wiki page id: {args.page_id}")
    path = ROOT / normalize_path(args.path)
    if not path.exists():
        raise SystemExit(f"file does not exist: {args.path}")
    text = path.read_text(encoding="utf-8-sig")
    block = render_block(pages[args.page_id])
    found = False

    def replace(match: re.Match[str]) -> str:
        nonlocal found
        if match.group(1) == args.page_id:
            found = True
            return block
        return match.group(0)

    updated = MANAGED_BLOCK_PATTERN.sub(replace, text)
    if not found:
        if not args.insert:
            raise SystemExit(f"managed block not found for {args.page_id}; use --insert to append one")
        updated = text.rstrip() + "\n\n" + block + "\n"
    if args.dry_run:
        print(updated)
        return 0
    path.write_text(updated, encoding="utf-8-sig")
    print(json.dumps({"updated": rel(path), "page_id": args.page_id, "inserted": not found}, ensure_ascii=False, indent=2))
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Export Wiki pages into author-facing generated reference documents.")
    subparsers = parser.add_subparsers(required=True)

    export = subparsers.add_parser("export-all", help="Generate all configured Wiki projection documents.")
    export.add_argument("--check", action="store_true", help="Read-only comparison; exit 1 if any document needs exporting.")
    export.set_defaults(func=command_export)

    pack = subparsers.add_parser("export-pack", help="Generate a temporary scene/plot/external-AI collaboration pack.")
    pack.add_argument("query", help="写作问题、场景关键词或剧情讨论问题")
    pack.add_argument("--type", dest="pack_type", default="scene", choices=sorted(PACK_TYPE_TITLES), help="导出包类型")
    pack.add_argument("--output", help="Markdown output path. Defaults to context_packs/generated/.")
    pack.add_argument("--json-output", help="JSON metadata output path. Defaults to the Markdown path with .json suffix.")
    pack.add_argument("--top-k", type=int, default=10, help="Context excerpt count")
    pack.add_argument("--wiki-k", type=int, default=8, help="Wiki page hit count before link expansion")
    pack.add_argument("--canon-k", type=int, default=10, help="Canon relation hit count")
    pack.add_argument("--use-vector", action="store_true", help="Add vector-cache supplements after keyword/relation recall.")
    pack.add_argument("--vector-k", type=int, default=4, help="Number of vector supplements when --use-vector is enabled.")
    pack.add_argument("--force-rebuild", action="store_true", help="Rebuild derived caches before generating the pack.")
    pack.add_argument("--no-write", action="store_true", help="Print Markdown instead of writing files.")
    pack.set_defaults(func=command_export_pack)

    block = subparsers.add_parser("update-block", help="Safely update or insert one managed Wiki block in a document.")
    block.add_argument("--path", required=True)
    block.add_argument("--page-id", required=True)
    block.add_argument("--insert", action="store_true")
    block.add_argument("--dry-run", action="store_true")
    block.set_defaults(func=command_block)

    args = parser.parse_args()
    raise SystemExit(args.func(args))


if __name__ == "__main__":
    main()
