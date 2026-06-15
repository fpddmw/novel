# novel_assistant

`novel_assistant/` is the local writing-assistant layer for `西幻史诗`.

The runtime has been rebuilt around three agent classes:

- `main_coordinator`: understands the author's goal, controls the smallest useful creative unit, gathers compact context, uses tools directly, calls character action agents, and integrates the final product.
- `character_action`: one instance per active character; roleplays situated action inside the scene, including observation, speech, silence, physical handling of reality, avoidance, misreading, and immediate consequence.
- `final_pass_gate`: a short pass/fail check after integration. It never repairs weak text.

The old skill-centered model is retired as a runtime. Skills and workflows are not default operating paths.

Multi-agent creative work must use character action agents only. Do not create subagents for atmosphere, caravan texture, history, dialogue, outline, scene detail, logistics, or economy. The coordinator handles those as context, tools, or judgement, then passes only the current situational pressure to the relevant character.

## Main Areas

- `LANGUAGE_POLICY.md`: Chinese for creative judgement and author-facing synthesis; English for machine-facing interfaces; bilingual source search when useful.
- `agent/`: runtime entry point. `agent/orchestration.md` points ordinary creative work to the new creative-agent layer.
- `creative_agents/`: active collaboration protocol and agent class definitions.
- `knowledge_base/`: confirmed project knowledge, Wiki pages, canon policy, entities, characters, factions, timelines, knowledge boundaries, information debts, and source records.
- `retrieval/`: derived relation assertions, search index, story graph, vector manifest, and local vector cache. These are rebuildable caches.
- `context_packs/`: temporary context-pack and export-pack mechanism.
- `tools/novel_assistant/`: rebuild, retrieval, sync, report, reference, and validation tools used directly by the main coordinator when helpful.
- `reports/`: temporary generated reports and workbench outputs.
- `evaluation/`: non-runtime regression cases.
- `development_plans/`: development notes and audits.
- `skills/` and `workflows/`: removed runtime centers; only README retirement notices remain.

## Operating Rule

Normal creative work should not start by selecting a skill. It should start by identifying the author's requested product and the smallest useful unit.

Character action is the first source of story life. Project knowledge, historical reference, mechanism support, and tool output support that action; they should not replace it.

Do not preserve weak material by adding psychology, symbolism, terminology, historical explanation, or mechanism after the fact. If a generated unit fails, discard the failed unit and regenerate from the failed boundary.

Do not ask character action agents for seed lists or trait displays. Define one current action-outline unit and ask what this person does now.

## Truth Boundary

Markdown/JSON/YAML source files are trusted truth. Relation assertions, search indexes, vector caches, generated context packs, reports, and evaluation files are derived or temporary.

Temporary roleplay output, brainstorms, diagnostics, historical checks, samples, and review notes do not enter `knowledge_base/` or retrieval truth unless the author explicitly confirms them as stable project material.

After confirmed canon edits:

```powershell
python .\novel_assistant\tools\novel_assistant\rebuild_all.py
```

## Export Packs

Use `wiki_projection.py export-pack` when the current material needs to leave the local agent layer as a compact collaboration packet:

```powershell
python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-pack "问题文本" --type scene
python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-pack "剧情/大纲问题" --type plot
python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-pack "外部 AI 写作任务" --type external_ai
```

`scene` exports an action-outline packet, `plot` exports a plot/discussion packet, and `external_ai` exports a stricter drafting packet for another AI. All outputs are temporary files under `context_packs/generated/` by default and are not canon.
