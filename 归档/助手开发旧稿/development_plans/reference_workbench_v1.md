# Reference Workbench V1

## Direction

The old history-only workbench has been lifted into a general reference bridge. It should support any writing problem where a detail, institution, technology, custom, profession, logistics chain, social practice, or invented-world mechanism needs stronger grounding before it appears on the page.

The workbench is not a fixed workflow and not a canon store. It prepares questions, records inspected sources, and synthesizes usable mechanisms. The active agent still decides whether the current creative task needs external research, internal Wiki support, pure design reasoning, prose downtoning, deletion, or no tool call.

## Domain Shape

`reference_workbench.py` supports these domain lenses:

- `history`: historical and material-culture reference.
- `modern`: contemporary institutions, professions, law, media, city life, logistics, and social routines.
- `science`: science-fiction and future-facing mechanisms such as technology, infrastructure, orbital conditions, ecology, communication delay, and governance.
- `worldbuilding`: pure secondary-world design where the support may come from internal consistency rather than real history.
- `profession`: procedure-heavy work such as medicine, investigation, administration, craft, military, trade, or education.
- `authority`: institutions, jurisdiction, documents, rules, and public power.
- `travel_post`: travel, messaging, routes, delay, couriers, and public information flow.
- `auto`: chooses a useful mix from the natural-language question.

`historical_workbench.py` remains as a compatibility wrapper. New non-historical work should use `reference_workbench.py`.

## Implemented Shape

- `reference_workbench.py prepare` creates a temporary brief with likely domains, source types, search questions, research focus, and a source-notes template.
- `reference_workbench.py source add/list/clear` maintains a temporary inspected-source ledger so the active agent can record web or internal-source findings without hand-writing JSON.
- `source add` can mark source standing as `external_reference`, `project_canon`, `project_draft`, or `design_premise`, so historical analogy, trusted project truth, current manuscript continuity, and temporary invention stay visibly separate.
- `reference_workbench.py synthesize` reads the ledger and optional source notes, then writes a temporary report with source ledger, source standing, confidence, grounded mechanisms, gaps, adaptation boundaries, and prose entry points.
- `reference_workbench.py prepare --question-packet ...` can read optional `detail_support_question` packets from `detail_accountability.py`.
- `historical_workbench.py` delegates to the same implementation with a historical default domain and legacy report paths.
- Reports stay under `novel_assistant/reports/reference_workbench/` or the historical compatibility directory. Both are excluded from retrieval truth.

## Source Input Experience

The intended use is lightweight:

1. The agent prepares a reference brief when grounding would improve the answer.
2. The agent uses Codex web lookup for factual external material, or project Wiki/source files for internal invented-world material.
3. Each inspected source can be added to the temporary ledger with title, URL or project path if available, source standing, note, mechanism, limit, source type, and reliability.
4. The agent synthesizes the ledger into writing-facing material.

This reduces manual source-file handling without making the author approve every source one by one.

## Operating Boundary

The script does not browse by itself. Codex web lookup remains the research actor when external facts matter. The project tool preserves the shape of the evidence and keeps the canon boundary visible.

For pure invented-world work, the workbench can still be useful: the “sources” may be Wiki pages, accepted manuscript facts, setting notes, or explicit design premises. The report now separates internal support from external reference and should not pretend invented material has historical authority.

Reference material becomes durable only after the author confirms that a mechanism, source record, institution, custom, object, technology, procedure, or world rule should enter Wiki or another trusted source layer.

## Next Work

- Improve the ledger renderer so a batch of sources can be reviewed as a compact author-facing list when persistence may be useful.
- Add better source summaries for science/modern/professional questions without turning the tool into a rigid checklist.
- Keep all outputs temporary unless canon sync is explicitly requested.
