# Development Plans

This directory stores non-canon development planning for the local writing-assistant infrastructure.

Planning files are not runtime skills, not story context, and not retrieval truth. They stay excluded from indexing so design notes do not pollute creative work.

## Active Plan

- `wiki_automation_and_projection_v1.md`: the current Wiki-first automation track. It consolidates the previous graph, activation, retrieval, projection, persistence, RAG, and historical-loop ideas into one maintained direction.
- `assistant_usability_audit_2026_06_01.md`: the latest practical audit of what still limits the assistant in ordinary creative use. It records current gaps around Wiki coverage, graph noise, broad creative retrieval, style lint, online history, and generated-detail accountability.
- `reference_workbench_v1.md`: the current implementation note for the general reference bridge: Codex web lookup when useful, temporary source ledgers, synthesis reports, and persistence boundaries across history, modern reality, science fiction, professional procedure, and pure worldbuilding support.
- `historical_workbench_v1.md`: superseded compatibility note for the earlier historical research bridge. Keep it as background while new work should update `reference_workbench_v1.md`.

## Current Direction

The project now uses this source-of-truth hierarchy:

1. Wiki Markdown and confirmed knowledge files are trusted source material.
2. Relationship graph, search index, vector cache, context packs, reports, and projection files are derived views.
3. Possible persistence items go first into `reports/persistence_inbox/`, not into the knowledge base.
4. Author-facing generated files under `设定相关/generated_*.md` and `第一卷/generated_*.md` are exported reading views, not editable truth.

## Cleaned Up

Older plan documents have been removed after being superseded by the Wiki-first track:

- relationship graph v2 planning is now implemented as a derived layer and folded into the active plan.
- activation tree v1 has been replaced by Wiki link/status/scope based activation.
- separate context, Chinese retrieval, canon sync, vector, online historical loop, and simulation plans have been consolidated into the active plan or the general `reference_workbench_v1.md` line.

Future development should update the active plan, the usability audit, or create a new replacement plan only when it clearly supersedes the current direction.
