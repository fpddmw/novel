# Assistant Usability Audit 2026-06-01

This document records the current practical gaps found during hands-on testing of the local writing-assistant system. It is a development note, not canon, not a skill, and not retrieval truth.

## Purpose

The system already has a workable Wiki-first skeleton, relationship graph, context pack generator, local vector-cache interface, and skill library. The remaining problem is not whether the directories exist; it is whether the assistant reliably becomes more useful during ordinary creative conversation.

This audit should guide future implementation work without turning one test conversation into hard-coded behavior.

## Current Findings

### Wiki Coverage Is Still Thin

The Wiki layer works structurally, but it currently has too few pages to carry the project alone. The maintenance report showed multiple important entities without Wiki pages, including major characters, factions, locations, and terms.

Development implication:

- expand high-frequency Wiki pages for major characters, factions, places, terms, and durable world mechanisms;
- prefer readable Markdown pages over adding more dense JSON fields;
- keep generated exports as reading views, not source truth.

### Manuscript-Derived Relation Candidates Are Noisy

The graph can surface useful draft evidence, such as possible household/profession links across chapters. It also produces false or weak candidates from ordinary Chinese prose.

Development implication:

- keep manuscript extraction as candidate evidence only;
- improve candidate filtering and grouping;
- make candidate review easier without automatically promoting draft material;
- preserve source path, chapter, line/field, confidence, and status on every candidate.

### Creative Retrieval Is Too Easily Pulled Toward Broad Outline Material

Specific scene or continuity questions work better than broad creative questions. A query such as “what could happen next” can over-recall large future-planning sections and make the assistant follow outline inertia instead of exploring local creative possibilities.

Development implication:

- improve context-pack ranking for open creative questions;
- prioritize current page state, character knowledge, available pressure, relationship temperature, and optional historical mechanisms before future outline chunks;
- keep planned material visible but lower-authority and clearly marked.

### Style Lint Is Only A Bottom-Layer Scanner

`style_lint.py` can catch some sentence-level risks, but a clean lint result does not mean prose has good narrative execution. It missed larger issues such as static scene movement, unearned significance, and AI prose path dependence.

Development implication:

- keep `style_lint.py` as a surface signal tool;
- do not treat it as the implementation of `narrative_execution_review`;
- future review tooling should focus on paragraph movement, scene function, pressure, knowledge boundaries, and whether generated details earn their page weight.

### Historical Workbench Needs A Real Online Research Loop

The offline historical workbench can prepare research directions, but it cannot verify facts, compare sources, or produce citations. This is insufficient for the author’s intended use: historical and material-culture reference as a source of immersion, mechanisms, and prose-level texture.

Development implication:

- add a web-backed research workflow;
- prefer reliable sources such as academic pages, museums, libraries, primary-source-adjacent collections, and strong reference works;
- produce temporary research briefs with source links, confidence, adaptation boundaries, and natural prose entry points;
- only sync historical mechanisms after explicit author confirmation.

### Skills Are Conceptually Strong But Tool Support Is Uneven

The skill library now frames the right judgement habits. The weak point is that some tools only prepare material and do not guarantee mature judgement.

Observed state:

- `project_context_retrieval`: useful for concrete questions; needs better intent reading for broad creative prompts.
- `continuity_logic_check`: stronger with relationship graph support; needs cleaner candidate layers.
- `creative_direction_brief`: good principle; needs better retrieval inputs and more mature path comparison.
- `historical_reference_check`: good principle; needs online research capability.
- `character_voice_alignment`: usable when voice cards exist; coverage remains limited.
- `narrative_execution_review`: important, but cannot be reduced to current lint output.
- `canon_sync_after_approval`: safe boundary; should become more Wiki-first over time.

## Design Accountability For Invented Texture

The assistant should not become timid about inventing details. The desired behavior is more rigorous invention.

When generated prose introduces a conspicuous object, mark, custom, phrase, material detail, procedure, or historical-looking practice, that detail should be treated as something that needs to exist in the world. It should have cause, users, social mechanism, material conditions, provenance, historical analogy, or later consequence proportional to the attention it receives on the page.

Development implication:

- generation tools and review tools should detect high-weight invented details;
- the assistant should either support the detail with real design or remove it before delivery;
- future canon sync should not promote a naked label without the surrounding mechanism that makes it real.

## Development Priorities From This Audit

1. Expand high-value Wiki pages.
2. Clean manuscript-derived relation candidates and improve review ergonomics.
3. Improve context-pack ranking for open creative questions.
4. Build an online historical research loop.
5. Keep `style_lint.py` as a bottom-layer scanner while improving narrative execution review support.
6. Add non-indexed evaluation prompts that test retrieval quality, status separation, outline resistance, historical evidence use, and generated-detail accountability.

## Documentation Links

- Overview roadmap: `novel_assistant/ROADMAP.md`
- System guide: `novel_assistant/PROJECT_GUIDE.zh-CN.md`
- Active Wiki automation track: `novel_assistant/development_plans/wiki_automation_and_projection_v1.md`
- Author methodology memory: `novel_assistant/knowledge_base/wiki/meta/author_preferences.md`

