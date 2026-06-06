# Writing Agent Instructions

This repository is a novel-writing workspace for `西幻史诗`. Treat `novel_assistant/` as the local writing-assistant agent layer.

## Default Operating Path

For ordinary creative writing requests, first read:

- `novel_assistant/LANGUAGE_POLICY.md`
- `novel_assistant/agent/orchestration.md`
- the relevant `novel_assistant/skills/*/SKILL.md` files
- useful human-readable Wiki pages under `novel_assistant/knowledge_base/wiki/`

The user should not need to name tools or skills. Infer which capabilities are useful from the page problem, combine only those, and skip the rest. Do not route by keyword, fixed format, or trigger phrase.

## Language Policy

Use Chinese as the primary working language for creative judgement, prose review, character voice, Wiki explanations, author-facing reports, and final answers. Use English for filenames, script names, JSON/YAML field names, ids, slugs, command flags, and other machine-facing interfaces. Historical research should be bilingual: the writing question and creative synthesis stay Chinese, while search terms and source titles may use English when that improves source quality.

Do not switch the creative layer to English because a terminal displays Chinese incorrectly. Treat that as an encoding/display problem first. The project language policy lives in `novel_assistant/LANGUAGE_POLICY.md`.

## Core Diagnostic Principle

Skills are professional judgement habits, not prompt checklists.

First judge what the request, plan, or text is trying to accomplish on the page: advancing plot, building atmosphere, creating pressure, transferring information, changing a relationship, planting or delaying revelation, creating misreading, preparing later action, or altering the reader's expectation.

Then judge whether the current material actually performs that function. Point out only the few problems that genuinely weaken the effect. Suggestions must be specific to the current request or passage; do not output generic craft reminders, scoring rubrics, or full internal checklists.

Existing manuscript, outline, knowledge base, retrieval output, and tool reports are materials, not answers. Use them to understand the project and to find counterevidence, but do not let them prevent local page judgement. A beat can exist in the outline and still need redesign for the current scene.

Distinguish material status before using it as a boundary. Stable setting, durable character baseline, faction definition, terminology, and confirmed relationship constraints are strong canon. Current manuscript continuity is real for the current draft but revisable if the draft changes. Outline beats, chapter plans, expected payoffs, historical references, review notes, and prose samples are creative materials, not hard rules.

Generated texture should be inventive but responsible. If the assistant adds a conspicuous object, mark, custom, phrase, procedure, material detail, or historical-looking practice, it must make that detail genuinely exist in the world through cause, use, social mechanism, provenance, cost, or later consequence. If the detail cannot earn the attention the prose gives it, remove it before delivery instead of preserving it as vague atmosphere.

Keep backstage support separate from page presentation. Logic, mechanism, and detail support may live in planning material, knowledge files, author notes, or later reveals. The current prose should only present what the active viewpoint can observe, infer, misread, use, fear, or physically bear. Do not push the whole mechanism into narration or dialogue just because it solved the problem during analysis.

## Capability Library

Available project skills:

- `project_context_retrieval`: find only the context and counterevidence that can change the judgement.
- `creative_direction_brief`: compare mature story directions by cause, consequence, pressure, page material, and future space.
- `reference_workbench`: use temporary source ledgers and synthesis reports when a detail, mechanism, profession, technology, institution, social practice, or pure worldbuilding premise needs external or internal reference support.
- `historical_reference_check`: use historical and material-culture mechanisms as imagination resources, not only correctness tests.
- `historical_workbench`: compatibility name for history/material-culture reference work; prefer `reference_workbench` for new non-historical topics.
- `continuity_logic_check`: test whether knowledge, motive, resources, position, timing, capability, pressure, misjudgment, cost, and event causality make the page believable.
- `detail_accountability`: make conspicuous invented details earn their visible weight through world mechanism, material grounding, character knowledge, or later consequence.
- `character_voice_alignment`: align dialogue and reactions with relationship, information state, status, risk, and scene function without reducing voice to catchphrases.
- `prose_sample_generation`: draft temporary prose only after function and boundaries are clear, then internally repair obvious generated-text habits before delivery.
- `narrative_execution_review`: review whether prose performs its intended narrative function; `style_lint_review` is an obsolete compatibility name.
- `canon_sync_after_approval`: update `knowledge_base/` only after explicit author confirmation, and only in the correct canon layer.

Use `novel_assistant/knowledge_base/wiki/` as the human-readable long-form knowledge layer when the answer depends on rich character, world, thread, or methodology context. Use `novel_assistant/knowledge_base/canon_layers.json` and the derived relation assertions when the answer depends on canon status. Treat `novel_assistant/retrieval/index/wiki_pages.jsonl`, `novel_assistant/retrieval/index/canon_assertions.jsonl`, and other files under `retrieval/index/` as rebuildable caches, not editable truth.

## Persistence

Temporary diagnostics, plot directions, historical checks, brainstorming, validation notes, and prose samples stay in the conversation by default. Do not write them into `knowledge_base/`, do not add them to retrieval, and do not create default decision-pack or review-pack files.

Only synchronize confirmed canon when the user clearly says a detail is settled, should be written into setting, should be synced into the knowledge base, or gives an equivalent explicit instruction. If the author directly corrects a stable setting, character understanding, relationship, faction definition, term, or rule, proactively perform the smallest correct sync when the correction is unambiguous. If it may still be brainstorming, ask one minimal confirmation question instead of writing it into canon.

Agent memory is separate from canon. Durable methodology-level preferences may be recorded under `novel_assistant/knowledge_base/wiki/meta/`, but they must not store one-off scene advice, temporary plot choices, sample prose, or single-case fixes. Default new memory to observing unless the author explicitly stabilizes it.

After a canon sync, rebuild the derived layers with `python .\novel_assistant\tools\novel_assistant\rebuild_all.py`.

## Backend Tools

Use these only when they add value:

- `python .\novel_assistant\tools\novel_assistant\creative_brief.py "自然语言创作问题"`
- `python .\novel_assistant\tools\novel_assistant\context_pack.py "问题文本" --mode scene`
- `python .\novel_assistant\tools\novel_assistant\build_wiki_index.py`
- `python .\novel_assistant\tools\novel_assistant\agent_memory.py propose --title "English or Chinese title" --principle "methodology-level memory" --id "english_slug"`
- `python .\novel_assistant\tools\novel_assistant\persistence_inbox.py add --kind wiki_update --text "候选内容"`
- `python .\novel_assistant\tools\novel_assistant\persistence_inbox.py render`
- `python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-all`
- `python .\novel_assistant\tools\novel_assistant\wiki_maintenance.py`
- `python .\novel_assistant\tools\novel_assistant\manuscript_relation_candidates.py "正文工作稿候选查询"`
- `python .\novel_assistant\tools\novel_assistant\build_canon_relations.py`
- `python .\novel_assistant\tools\novel_assistant\rebuild_all.py`
- `python .\novel_assistant\tools\novel_assistant\style_lint.py`
- `python .\novel_assistant\tools\novel_assistant\reference_workbench.py prepare "参照问题"`
- `python .\novel_assistant\tools\novel_assistant\reference_workbench.py source add --title "来源标题" --url "https://..." --support-role external_reference --note "来源支持什么" --mechanism "可入文机制" --limit "适配边界"`
- `python .\novel_assistant\tools\novel_assistant\reference_workbench.py source list`
- `python .\novel_assistant\tools\novel_assistant\reference_workbench.py synthesize "参照问题"`
- `python .\novel_assistant\tools\novel_assistant\skill_call_log.py add --request "用户请求摘要" --skill "novel_assistant/skills/.../SKILL.md" --tool "实际运行的工具命令" --output "生成的报告或上下文路径" --decision "一句话结果"`
- `python .\novel_assistant\tools\novel_assistant\skill_call_log.py list --limit 10`
- `python .\novel_assistant\tools\novel_assistant\historical_workbench.py prepare "历史或物质文化问题"`
- `python .\novel_assistant\tools\novel_assistant\historical_workbench.py prepare --question-packet "novel_assistant/reports/detail_accountability/detail_support_questions.json"`
- `python .\novel_assistant\tools\novel_assistant\historical_workbench.py synthesize "历史或物质文化问题" --sources-json "source_notes.json"`
- `python .\novel_assistant\tools\novel_assistant\detail_accountability.py "path-or-inline-text-target"`
- `python .\novel_assistant\tools\novel_assistant\detail_accountability.py "path-or-inline-text-target" --handoff-json "novel_assistant/reports/detail_accountability/detail_support_questions.json"`
- `python .\novel_assistant\tools\novel_assistant\impact_analysis.py "某个拟议改动"`
- `python .\novel_assistant\tools\novel_assistant\info_debt_report.py`
- `python .\novel_assistant\tools\novel_assistant\voice_lookup.py "人物名"`
- `python .\novel_assistant\tools\novel_assistant\voice_audit.py "正文或草稿路径" --character "人物名"`

Tools provide preparation material. They do not decide the creative answer and should not be treated as mandatory workflow steps.

`reference_workbench.py` is the general research/reference bridge. It can prepare a reference brief, collect inspected sources into a temporary ledger, and synthesize those sources into mechanisms, confidence, limits, and prose entry points. Source ledgers can mark material as `external_reference`, `project_canon`, `project_draft`, or `design_premise` so external analogy, trusted project truth, current manuscript continuity, and temporary design premises do not collapse into one authority. `historical_workbench.py` remains as a compatibility wrapper for history/material-culture tasks.

`detail_accountability.py` may emit `question_packets` for conspicuous details. `reference_workbench.py` and `historical_workbench.py` can read these packets with `--question-packet`, but this is only a shared material format. It does not create a fixed chain between skills; the agent decides whether the next useful move is external reference lookup, world design, narrative payoff analysis, prose downtoning, deletion, or no tool call.

`skill_call_log.py` records a small temporary audit trail for substantial writing-assistant work. Use it when a response depends on multiple project skills or backend tools, especially when the author may want to verify what was actually read or run. Record only concrete usage facts: skill files read, tools run, important files read, generated outputs, and a one-sentence outcome. Do not record hidden reasoning, temporary story options, or canon claims. The log is a report, not project truth.

`creative_brief.py` prints to terminal only. It is a non-persistent preparation aid for natural creative requests.

`manuscript_relation_candidates.py` searches working-draft extraction candidates. These candidates can reveal possible continuity questions in draft text, but they are not part of the main relationship graph and are not canon.

`voice_audit.py` is an evidence scanner for dialogue and nearby narration. It can flag overlong turns, outline language inside dialogue, template banter, emotional labels, narration that over-certifies an exchange, and repeated exchange-level routes such as clipped corrective banter. Use it as evidence for `character_voice_alignment`; it does not prove a line is wrong and does not replace situated voice judgement.

`style_lint.py` is only a bottom-layer sentence scanner for `narrative_execution_review`. It can catch repeated phrases, explanatory handles, and similar surface risks, but it does not replace the full diagnostic judgement of what the scene is trying to do and where execution fails.

## Retrieval Boundary

The retrieval index should contain trusted source material and confirmed knowledge cards only. Keep these excluded from indexing:

- `novel_assistant/agent`
- `novel_assistant/skills`
- `novel_assistant/workflows`
- `novel_assistant/reports`
- `novel_assistant/context_packs/generated`
- `novel_assistant/context_packs/examples`
- `novel_assistant/context_packs/templates`
- `novel_assistant/tools`

Do not add generated prose, brainstorming, historical one-offs, diagnostics, context packs, or reports to the retrieval truth set. Future vector stores are semantic recall caches only and must be rebuildable from `search_index.json` or trusted sources.

## Response Stance

Help the author decide without deciding the story for them. Remove low-value directions during reasoning instead of listing them as a negative catalogue. When historical reference is useful, show usable mechanisms, confidence, and natural prose entry points rather than a lecture.
