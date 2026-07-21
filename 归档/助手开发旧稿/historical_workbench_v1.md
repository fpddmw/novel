# Historical Workbench V1

Status: superseded compatibility note. New development should use `reference_workbench_v1.md`. `historical_workbench.py` remains available as the history/material-culture face of the broader reference workbench.

## Direction

Historical support should behave like a research-to-writing bridge, not like an offline plausibility generator. The active agent performs web lookup when factual precision matters; the repository provides the temporary structure that keeps sources traceable and prevents one research pass from becoming canon.

## Implemented Shape

- `historical_workbench.py prepare` creates search questions, research lenses, preferred source types, and a source-notes template.
- `historical_workbench.py synthesize` accepts inspected source notes and produces a temporary report with source ledger, confidence, grounded mechanisms, gaps, adaptation boundary, and prose entry points.
- `historical_workbench.py prepare --question-packet ...` can read optional `detail_support_question` packets from `detail_accountability.py` and turn the selected detail into a focused research brief.
- `detail_accountability.py --handoff-json ...` can emit portable detail support packets without calling the workbench.
- `skills/historical_workbench/SKILL.md` tells agents how to use Codex web lookup without hardening temporary research.
- Reports stay under `novel_assistant/reports/historical_workbench/`, which remains excluded from retrieval truth.

## Operating Boundary

The script does not browse by itself. This is deliberate: Codex web lookup is the research actor, while the project tool preserves the shape of the evidence and the canon boundary.

The detail-to-history bridge is interoperability, not orchestration. A packet preserves the local problem shape of a conspicuous detail; it does not require historical lookup, enforce skill order, or decide whether the detail should be kept.

Historical material becomes durable only after the author confirms that a mechanism, source record, institution, custom, object, or world rule should enter Wiki or another trusted source layer.

## Next Work

- Improve source-note intake so the active agent can pass inspected web sources into synthesis with less manual file handling.
- Add optional report sections for manuscript integration: which detail can enter prose lightly, which detail should be named, and which detail becomes a story promise.
- Improve packet selection ergonomics when a detail report contains many candidates.
- Keep all outputs temporary unless canon sync is explicitly requested.
