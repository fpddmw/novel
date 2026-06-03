# novel_assistant

This is the local writing-assistant layer for `西幻史诗`. It supports natural author conversation with project-aware retrieval, canon maintenance, continuity inspection, historical mechanism research, voice/style support, detail accountability, and temporary prose generation.

It does not replace the manuscript. It also does not turn brainstorming, samples, reports, or research notes into canon unless the author explicitly confirms a stable setting, character, relationship, term, rule, faction definition, source record, or current-draft continuity fact.

## Main Areas

- `LANGUAGE_POLICY.md`: language boundary for the assistant: Chinese for creative judgement, English for machine interfaces, bilingual historical research.
- `PROJECT_GUIDE.md`: current architecture, workflow, implementation boundaries, and maintenance map.
- `PROJECT_GUIDE.zh-CN.md`: 中文版项目说明，便于直接阅读和审阅当前逻辑。
- `agent/`: judgement principles for combining skills without fixed workflows.
- `skills/`: runtime capability habits. Skills are not test cases or trigger checklists.
- `knowledge_base/`: confirmed cards, canon policy, entity dictionary, source registry, voice library, timelines, knowledge boundaries, and information debts.
- `retrieval/`: derived relation assertions, JSON index, vector manifest, and local vector cache boundary.
- `context_packs/`: temporary context-pack mechanism.
- `tools/novel_assistant/`: rebuild, retrieval, sync, report, historical, and validation tools.
- `reports/`: temporary generated reports.
- `evaluation/`: non-runtime regression prompts, excluded from retrieval and skills.
- `development_plans/`: non-runtime development plans and acceptance criteria, excluded from retrieval and canon.
- `workflows/`: older workflow references; runtime judgement should follow `agent/` and `skills/`.

## Common Maintenance Commands

```powershell
python .\novel_assistant\tools\novel_assistant\rebuild_all.py
python .\novel_assistant\tools\novel_assistant\canon_sync.py route "作者确认或纠正文本" --confirmed
python .\novel_assistant\tools\novel_assistant\continuity_candidates.py
python .\novel_assistant\tools\novel_assistant\reference_workbench.py prepare "当前写作或参照问题" --domain auto
python .\novel_assistant\tools\novel_assistant\reference_workbench.py source add --title "来源标题" --url "https://..." --support-role external_reference --note "来源实际支持什么" --mechanism "可入文机制" --limit "适配边界"
python .\novel_assistant\tools\novel_assistant\reference_workbench.py synthesize "当前写作或参照问题"
python .\novel_assistant\tools\novel_assistant\historical_workbench.py prepare "当前历史或物质文化问题"
python .\novel_assistant\tools\novel_assistant\detail_accountability.py "第一卷/正文/01_石桥镇.md"
python .\novel_assistant\tools\novel_assistant\detail_accountability.py "第一卷/正文/01_石桥镇.md" --handoff-json "novel_assistant/reports/detail_accountability/detail_support_questions.json"
python .\novel_assistant\tools\novel_assistant\historical_workbench.py prepare --question-packet "novel_assistant/reports/detail_accountability/detail_support_questions.json"
python .\novel_assistant\tools\novel_assistant\context_pack.py "自然语言问题" --mode scene --use-vector
python .\novel_assistant\tools\novel_assistant\validate_isolation.py
```

Ordinary writing requests should not require the author to run these. The agent uses them only when they add value.

Context packs group material by standing: current page/manuscript state, strong boundaries, variable space, planning material, reference material, and voice/style. This keeps future outlines useful without letting them automatically dominate open creative questions.

## Truth Boundary

Markdown/JSON/YAML source files are trusted truth. Relation assertions, search indexes, vector caches, context packs, reports, and evaluation outputs are derived or temporary and must be rebuildable.

After confirmed canon edits, run `rebuild_all.py`. If any derived cache disagrees with a source file, the source file wins.

## Language Boundary

The assistant should use Chinese for creative judgement, narrative review, character voice, Wiki prose, and author-facing explanations. File names, script names, schema fields, ids, slugs, and command flags stay English. Historical research is bilingual: use English search terms when they improve source quality, then synthesize the writing value in Chinese.

## Reference Workbench

`reference_workbench.py` is the general reference bridge. It supports historical, modern, science-fiction, professional, and worldbuilding reference questions. For the current fantasy project, its useful core is source standing: `external_reference`, `project_canon`, `project_draft`, and `design_premise` stay separate in temporary reports. `historical_workbench.py` remains as a compatibility wrapper for history/material-culture topics.
