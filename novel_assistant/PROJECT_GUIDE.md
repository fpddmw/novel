# Novel Assistant Project Guide

This document describes the current runtime architecture, source boundaries, and maintenance model for `novel_assistant/`.

The project has moved from a skill-centered runtime to a three-class creative-agent runtime. `skills/` and `workflows/` are no longer default operating paths.

## 1. Purpose

`novel_assistant/` is the local writing-assistant layer for `西幻史诗`. It is not an autonomous novelist and not a plot database.

Its job is to help the assistant:

- control creative scale and avoid long low-quality generation;
- let character action drive story movement;
- retrieve only context that can change the current small unit;
- distinguish stable canon, current draft continuity, outline intention, reference material, and temporary exploration;
- maintain the knowledge base only after explicit confirmation.

## 2. Runtime Architecture

There are only three active agent classes:

- `main_coordinator`: understands the user request, chooses the product type and smallest useful unit, gathers context, uses tools directly, calls character action agents, and integrates the final product.
- `character_action`: one instance per active character; roleplays situated action inside the scene, including observation, speech, silence, physical interaction, avoidance, misreading, and immediate consequence.
- `final_pass_gate`: a short pass/fail gate after integration. It never repairs weak text.

Do not create separate standing agents for history, atmosphere, scene, detail, dialogue, outline, time pressure, information flow, or review. These are main-coordinator responsibilities or direct tool uses.

Multi-agent creative work must use character action agents only. Valid subagents are named active characters or specific present unnamed people, such as a particular driver, guard, innkeeper, clerk, or witness. Do not create material agents for atmosphere, caravan texture, history, dialogue, outline, scene detail, logistics, economy, or route support.

Runtime documents:

- `agent/orchestration.md`
- `creative_agents/collaboration_protocol.md`
- `creative_agents/main_coordinator.md`
- `creative_agents/character_action.md`
- `creative_agents/final_pass_gate.md`

## 3. Runtime Flow

For ordinary creative work:

1. The main coordinator identifies the requested product: discussion, brainstorm, beat refinement, prose, dialogue run, revision, setting answer, or canon sync.
2. It chooses the smallest useful unit: one exchange, one action consequence, one paragraph turn, one beat, or one local mechanism decision.
3. It gathers only necessary context: character knowledge, relationship state, location, hard canon, current pressure, and forbidden reveals.
4. It calls character action agents when character behavior should drive the unit.
5. It uses tools directly when reference, history, mechanism, continuity, or canon support matters.
6. It integrates the result into the user's requested product.
7. The final pass gate accepts or rejects the unit. Failure returns the unit to the coordinator for regeneration, not patching.

If subagents are used, they must receive one concrete current action-outline unit. Do not ask them for 6-10 scene seeds, daily-life texture, trait displays, or chapter arcs. Give a visible pressure and a forbidden boundary, then ask for the character's immediate action, optional line, withheld thought, and small consequence.

Core rule:

> Main coordinator controls target and boundary. Character action creates story life. Final pass gate judges only survival. Knowledge, history, mechanism, and detail are coordinator-used materials, not standing creative agents.

## 4. Directory Roles

- `agent/`: runtime entry point.
- `creative_agents/`: active collaboration protocol and agent responsibilities.
- `knowledge_base/`: trusted source knowledge: Wiki, character cards, faction cards, glossary, timelines, chapter plans, knowledge boundaries, information debts, foreshadowing, source registry, canon policy, and manuscript status.
- `retrieval/`: derived relation assertions, search index, story graph, vector manifest, and vector cache.
- `context_packs/`: temporary context packs and export packs for specific questions or external collaboration.
- `tools/novel_assistant/`: rebuild, retrieval, sync, reference, reporting, and validation tools.
- `reports/`: temporary reports and workbench output.
- `evaluation/`: non-runtime regression cases.
- `development_plans/`: development notes and audits.
- `skills/`: former skill files have been removed from the active tree; only the retirement notice remains.
- `workflows/`: former workflow files have been removed from the active tree; only the retirement notice remains.

## 5. Canon And Source Status

Trusted truth lives in Markdown/JSON/YAML source files. Derived caches are never source truth.

Status meaning:

- Stable setting, character baselines, faction definitions, terminology, and confirmed relationship constraints are hard boundaries.
- Current manuscript continuity is real for the current draft but can change when the draft changes.
- Outlines, chapter plans, and future payoffs are creative material, not commands.
- Historical reference and mechanism research support texture and plausibility; they become canon only after author confirmation.
- Roleplay output, brainstorming, diagnostics, samples, context packs, and reports are temporary by default.

After confirmed canon edits:

```powershell
python .\novel_assistant\tools\novel_assistant\rebuild_all.py
```

## 6. Retrieval

The retrieval layer is hybrid:

- `build_canon_relations.py` rebuilds canon relation assertions.
- `build_wiki_index.py` rebuilds Wiki page indexes.
- `build_story_graph.py` rebuilds the story graph.
- `build_index.py` rebuilds the JSON search index.
- `build_vector_manifest.py` and `build_vector_index.py` rebuild local vector caches.
- `context_pack.py` generates temporary context packs for specific questions.
- `wiki_projection.py export-pack` generates temporary scene, plot/discussion, or external-AI collaboration packs.

`creative_agents/`, `agent/`, `skills/`, `workflows/`, `reports/`, `tools/`, `evaluation/`, `development_plans/`, and generated context packs must stay excluded from retrieval truth.

## 7. Tool Boundary

Tools are main-coordinator abilities, not independent creative agents.

Useful tools include:

- `context_pack.py`
- `wiki_projection.py export-pack` for `scene`, `plot`, and `external_ai` packets
- `reference_workbench.py`
- `historical_workbench.py`
- `voice_lookup.py`
- `voice_audit.py`
- `style_lint.py`
- `detail_accountability.py`
- `canon_sync.py`
- `rebuild_all.py`
- `validate_isolation.py`

Tool outputs are evidence or support material. The coordinator must compress them into constraints usable by the current unit.

Export packs write to `novel_assistant/context_packs/generated/` by default. They are disposable collaboration artifacts, not canon or retrieval truth.

## 8. Retired Skills And Workflows

`skills/*/SKILL.md` and the old workflow files have been removed from the current active tree. The checkpoint commit before cleanup preserves their last version for historical recovery.

They are not default operating paths, trigger lists, review pipelines, or output formats. Useful principles should be migrated into:

- `creative_agents/main_coordinator.md`
- `creative_agents/character_action.md`
- `creative_agents/final_pass_gate.md`
- tool documentation

Do not add new runtime skills or fixed workflows.

## 9. Architecture Check

The current architecture is working when:

- ordinary requests do not require the author to name a skill or tool;
- the coordinator advances one small unit at a time;
- character action can interact with reality without a prop menu;
- historical, mechanism, and knowledge-base support do not take over character scenes;
- the final gate accepts or rejects without repairing;
- temporary material does not enter `knowledge_base/` or retrieval truth;
- derived caches remain rebuildable and source files always win.
