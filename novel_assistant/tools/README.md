# tools

This directory contains backend support tools for the local writing assistant. Tools prepare evidence, caches, candidate reports, and maintenance output. They do not decide creative direction, and they do not turn temporary discussion into canon.

## Rebuild And Retrieval

```powershell
python .\novel_assistant\tools\novel_assistant\build_canon_relations.py
python .\novel_assistant\tools\novel_assistant\build_index.py
python .\novel_assistant\tools\novel_assistant\build_vector_manifest.py
python .\novel_assistant\tools\novel_assistant\build_vector_index.py
python .\novel_assistant\tools\novel_assistant\rebuild_all.py
python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-all --check
python .\novel_assistant\tools\novel_assistant\context_pack.py "问题文本" --mode scene --use-vector
python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-pack "剧情/大纲问题" --type plot
python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-pack "外部 AI 写作任务" --type external_ai
python .\novel_assistant\tools\novel_assistant\vector_search.py "自然语言问题"
```

`build_canon_relations.py` rebuilds relation assertions from trusted source files. It includes entity links, relationship targets, source metadata, source field paths, and canon status so the agent can distinguish stable/current material from planning.

`build_story_graph.py` rebuilds the derived graph used for relationship hints. Working-draft manuscript extractions are written to `novel_assistant/retrieval/index/manuscript_relation_candidates.jsonl` as review candidates, not mixed into the main graph.

`build_index.py` rebuilds the JSON keyword/entity/tag index from trusted sources.

`rebuild_all.py` also refreshes the four author-facing volumes under `设定集/`. `wiki_projection.py export-all` can refresh them independently; `export-all --check` compares directly with current Wiki sources without writing files or caches and returns exit code 1 when an export is stale. Unchanged exports retain their generation timestamps. Exports include secret objects, exclude pending/temporary/observing/deprecated pages and explicitly labelled candidate paragraphs, preserve adopted planning statuses, and rebase local links. Unknown kinds or statuses and source parsing errors stop the export instead of silently dropping material. Discussion alone never supplies export content.

`build_vector_manifest.py` writes the input manifest for vector caches. `build_vector_index.py` creates the current lightweight local vector cache under `novel_assistant/retrieval/vector_index/`; that directory is derived and ignored. The local backend is a replaceable interface, not the final authority.

`context_pack.py` assembles a temporary context pack. It separates retrieved material into current manuscript/page state, strong boundaries, variable space, planning material, reference material, and voice/style material. With `--use-vector`, it adds vector supplements after relation and keyword/entity recall.

`wiki_projection.py export-pack` assembles a portable Markdown packet from Wiki hits, relation boundaries, story-graph hints, and context excerpts. Use `--type scene` for action-outline planning, `--type plot` for plot or outline discussion, and `--type external_ai` when the packet will be handed to another AI for prose or dialogue drafting. These files default to `context_packs/generated/` and remain temporary.

## Canon Sync

```powershell
python .\novel_assistant\tools\novel_assistant\canon_sync.py route "作者确认或纠正文本" --confirmed
python .\novel_assistant\tools\novel_assistant\canon_sync.py apply --path "novel_assistant/knowledge_base/characters/ryan.json" --field "scene_rules" --mode append --value "确认后的稳定边界" --confirmed --reason "作者明确确认"
```

`canon_sync.py route` suggests the likely canon layer and source files. It is advisory.

`canon_sync.py apply` performs a minimal JSON edit inside `knowledge_base/` only after `--confirmed`, then runs `rebuild_all.py` by default and reports what changed, why, and what stayed out.

If a statement is still exploratory, do not pass `--confirmed`; the tool refuses to write and asks for one minimal confirmation.

## Candidate And Research Reports

```powershell
python .\novel_assistant\tools\novel_assistant\continuity_candidates.py
python .\novel_assistant\tools\novel_assistant\manuscript_relation_candidates.py "铁匠儿子"
python .\novel_assistant\tools\novel_assistant\reference_workbench.py prepare "当前写作或参照问题" --domain auto
python .\novel_assistant\tools\novel_assistant\reference_workbench.py source add --title "来源标题" --url "https://..." --support-role external_reference --note "来源实际支持什么" --mechanism "可入文机制" --limit "适配边界"
python .\novel_assistant\tools\novel_assistant\reference_workbench.py source list
python .\novel_assistant\tools\novel_assistant\reference_workbench.py synthesize "当前写作或参照问题"
python .\novel_assistant\tools\novel_assistant\historical_workbench.py prepare "当前写作问题"
python .\novel_assistant\tools\novel_assistant\historical_workbench.py synthesize "当前写作问题" --sources-json "source_notes.json"
python .\novel_assistant\tools\novel_assistant\detail_accountability.py "第一卷/正文/当前章节.md"
python .\novel_assistant\tools\novel_assistant\detail_accountability.py "第一卷/正文/当前章节.md" --handoff-json "novel_assistant/reports/detail_accountability/detail_support_questions.json"
python .\novel_assistant\tools\novel_assistant\historical_workbench.py prepare --question-packet "novel_assistant/reports/detail_accountability/detail_support_questions.json"
python .\novel_assistant\tools\novel_assistant\validate_isolation.py
```

`continuity_candidates.py` writes a temporary report under `reports/continuity_candidates/`. It does not judge canon; it lists items worth inspection, such as missing source paths, status mismatches, alias collisions, excluded material in the index, unresolved relation targets, or suspicious temporary markers in knowledge files.

`manuscript_relation_candidates.py` searches working-draft extraction candidates. It is useful when a continuity question may depend on draft-only mentions, but its output is never treated as main graph truth.

`detail_accountability.py` creates a temporary report under `reports/detail_accountability/`. It scans prose or notes for conspicuous details that may read as world promises, checks available Wiki/canon/entity/index support, and points toward formalizing, downshifting, replacing, or removing them. The JSON report includes optional `detail_support_question` packets so another capability can reuse the problem shape without forcing a workflow.

`reference_workbench.py` creates a temporary reference workbench under `reports/reference_workbench/`. `prepare` suggests source types, search questions, and a source-notes template. `source add/list/clear` manages an inspected-source ledger so the active agent can collect web findings, project Wiki paths, manuscript evidence, or temporary design premises without hand-writing JSON. `synthesize` turns the ledger and any extra source notes into source standing, grounded mechanisms, confidence, gaps, adaptation paths, and prose entry points. The tool itself does not browse and does not write to the knowledge base.

`historical_workbench.py` is a compatibility wrapper around `reference_workbench.py` with a historical/material-culture default domain and legacy report paths under `reports/historical_workbench/`.

`validate_isolation.py` checks that agent docs, skills, workflows, reports, generated context packs, tools, evaluation materials, research workspaces, and vector caches are not indexed.

## Other Support

```powershell
python .\novel_assistant\tools\novel_assistant\creative_brief.py "自然语言创作问题"
python .\novel_assistant\tools\novel_assistant\info_debt_report.py
python .\novel_assistant\tools\novel_assistant\voice_lookup.py "人物名"
python .\novel_assistant\tools\novel_assistant\style_lint.py
python .\novel_assistant\tools\novel_assistant\compile_manuscript.py
python .\novel_assistant\tools\novel_assistant\impact_analysis.py "拟议改动"
```

These are preparation aids. Reports and context packs are temporary. The agent still judges page function, continuity, voice, historical mechanism, and prose execution before answering.

`creative_brief.py` uses the same material-tier ordering as context packs. For broad creative questions, future outlines and chapter plans remain visible but are presented as planning material after current-page constraints and open creative space.

## Maintenance Rules

- Markdown/JSON/YAML remain trusted source truth.
- Files under `retrieval/index/`, `retrieval/vector_index/`, `reports/`, and `context_packs/generated/` are derived or temporary.
- New creative tools should default to terminal or conversation output, not knowledge-base writes.
- Do not add brainstorming, samples, historical one-offs, diagnostics, or tests to retrieval truth.
- After confirmed canon edits, run `rebuild_all.py`.
