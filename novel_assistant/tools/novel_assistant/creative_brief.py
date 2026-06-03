from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import context_pack


ROOT = Path(__file__).resolve().parents[3]
AGENT_GUIDE = ROOT / "novel_assistant/agent/orchestration.md"
SKILLS_DIR = ROOT / "novel_assistant/skills"

def skill_path(skill: str) -> str:
    return (SKILLS_DIR / skill / "SKILL.md").relative_to(ROOT).as_posix()


def available_skills() -> list[str]:
    return sorted(path.parent.name for path in SKILLS_DIR.glob("*/SKILL.md"))


def entity_lines(hits: list[dict[str, Any]]) -> list[str]:
    if not hits:
        return ["- No entity hit. The agent may still infer context from keywords."]
    return [
        f"- {hit.get('group')}: {hit.get('name')} (matched: {hit.get('matched_alias')})"
        for hit in hits
    ]


def source_overview(chunks: list[dict[str, Any]]) -> list[str]:
    seen: set[str] = set()
    lines: list[str] = []
    for chunk in chunks:
        path = chunk.get("path", "")
        if path in seen:
            continue
        seen.add(path)
        tier = chunk.get("material_tier", "support_context")
        lines.append(f"- `{path}` [{chunk.get('material_tier_label', context_pack.material_tier_label(tier))}]")
    return lines or ["- No source selected."]


def wiki_lines(wiki_hits: list[dict[str, Any]]) -> list[str]:
    if not wiki_hits:
        return ["- No Wiki page selected."]
    lines: list[str] = []
    for page in wiki_hits:
        tier = page.get("material_tier", context_pack.classify_wiki_material(page))
        lines.append(
            f"- `{page.get('path')}` {page.get('title')} "
            f"[{page.get('status')}; {context_pack.material_tier_label(tier)}]"
        )
    return lines


def render(
    query: str,
    chunks: list[dict[str, Any]],
    wiki_hits: list[dict[str, Any]],
    canon_hits: list[dict[str, Any]],
    hits: list[dict[str, Any]],
    keywords: list[str],
    skills: list[str],
    mode: str,
) -> str:
    lines: list[str] = []
    lines.append(f"# Creative Brief Prep: {query}")
    lines.append("")
    lines.append(f"- Generated: {datetime.now().isoformat(timespec='seconds')}")
    lines.append("- Persistence: terminal output only; do not save as canon or index material.")
    lines.append("")
    lines.append("## Agent Entry")
    lines.append("")
    lines.append(f"- Read `{AGENT_GUIDE.relative_to(ROOT).as_posix()}`.")
    lines.append("- Choose relevant capability documents by judgement, not by keyword trigger.")
    lines.append("")
    lines.append("## Available Capability Documents")
    lines.append("")
    lines.append("This is a library list, not a suggested stack. Review only the documents that affect the answer.")
    for skill in skills:
        lines.append(f"- `{skill_path(skill)}`")
    lines.append("")
    lines.append("## Entity Hits")
    lines.extend(entity_lines(hits))
    lines.append("")
    lines.append("## Retrieval Keywords")
    lines.append("、".join(keywords[:36]) if keywords else "n/a")
    lines.append("")
    lines.extend(context_pack.render_material_overview(chunks, wiki_hits, canon_hits, mode))
    lines.append("## Wiki Anchors")
    lines.extend(wiki_lines(wiki_hits))
    lines.append("")
    lines.append("## Canon Relation Anchors")
    if canon_hits:
        for item in canon_hits:
            lines.append(
                f"- [{item.get('canon_status')}/{item.get('canon_layer')}/{item.get('material_tier_label', context_pack.material_tier_label(context_pack.classify_assertion_material(item)))}] "
                f"{item.get('assertion')} (`{item.get('source_path')}`)"
            )
    else:
        lines.append("- No relation assertion selected. Read trusted source files directly if the judgement depends on canon.")
    lines.append("")
    lines.append("## Source Overview")
    lines.extend(source_overview(chunks))
    lines.append("")
    lines.append("## Context Anchors")
    if not chunks:
        lines.append("")
        lines.append("No context chunks found.")
    for index, chunk in enumerate(chunks, start=1):
        lines.append("")
        lines.append(f"### {index}. {chunk.get('title', Path(chunk.get('path', '')).stem)}")
        lines.append(f"- Source: `{chunk.get('path')}`")
        tags = chunk.get("tags", [])
        if tags:
            lines.append("- Tags: " + "、".join(tags[:10]))
        lines.append("")
        lines.append("```text")
        lines.append(context_pack.excerpt(chunk.get("text", ""), limit=520))
        lines.append("```")
    lines.append("")
    lines.append("## Agent Preparation Note")
    lines.append("")
    lines.append(
        "Use this output as preparation material, not as a verdict. Before answering, decide what the page problem is trying to accomplish, "
        "then treat canon relations and retrieved context as evidence and possible counterevidence rather than a substitute for local judgement. "
        "Stable and current-draft relation hits guard against contradictions; planned hits remain planning material and should not overrule current page function. "
        "If directions are compared, compare real differences in pressure, information movement, relationship movement, texture, or later space. "
        "If historical or material culture matters, translate it into usable mechanisms and confidence. Temporary options, checks, and samples stay out of the knowledge base unless the author explicitly confirms canon."
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="Prepare a non-persistent creative brief for the writing assistant agent."
    )
    parser.add_argument("query", help="Natural-language creative writing request.")
    parser.add_argument("--top-k", type=int, default=12, help="Number of context chunks to print.")
    parser.add_argument(
        "--mode",
        choices=sorted(context_pack.MODE_LABELS),
        default="brainstorm",
        help="Internal retrieval hint. This is not a user-facing workflow requirement."
    )
    args = parser.parse_args()

    config = context_pack.load_json(context_pack.CONFIG_PATH)
    index = context_pack.ensure_index(config)
    wiki_index = context_pack.ensure_wiki_index(config)
    canon_relations = context_pack.ensure_canon_relations(config)
    chunks, hits, keywords = context_pack.top_chunks(index, args.query, args.mode, args.top_k)
    wiki_hits = context_pack.top_wiki_pages(wiki_index, args.query, args.mode, hits, keywords)
    wiki_hits = context_pack.expand_wiki_pages_by_links(wiki_index, wiki_hits)
    canon_hits = context_pack.top_canon_assertions(canon_relations, keywords, hits, args.mode)
    skills = available_skills()
    print(render(args.query, chunks, wiki_hits, canon_hits, hits, keywords, skills, args.mode), end="")


if __name__ == "__main__":
    main()
