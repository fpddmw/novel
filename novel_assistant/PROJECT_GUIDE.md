# Novel Assistant Project Guide

This document explains how the current `novel_assistant/` layer works. It is a technical and operational map for judging whether the project logic is reasonable.

## 1. What This System Is

The project is a local writing-assistant layer for the novel workspace. It is not a separate novelist, not a plot database that decides the story, and not a pile of prompts.

Its job is to help an agent do four things better:

- retrieve the right project context without flooding the answer;
- distinguish confirmed canon, current draft continuity, outline intention, historical reference, and temporary exploration;
- surface relation-bearing material such as people, households, institutions, objects, public practices, knowledge boundaries, and chapter appearances;
- support creative judgement, prose review, historical mechanism research, dialogue/voice work, sample drafting, and confirmed canon synchronization.

The trusted source remains Markdown/JSON/YAML in the manuscript and `knowledge_base/`. Everything under `retrieval/index/`, vector caches, generated context packs, reports, and temporary research workspaces is rebuildable support.

## 1.1 Document Roles

- `LANGUAGE_POLICY.md`: project language boundary. Chinese is primary for creative judgement; English is reserved for machine-facing names and fields; historical research is bilingual.
- `README.md`: quick entry point for the author and agent.
- `PROJECT_GUIDE.md` / `PROJECT_GUIDE.zh-CN.md`: system guide explaining architecture, boundaries, tools, and maintenance.
- `ROADMAP.md`: development roadmap and priority overview.
- `development_plans/`: detailed tracks and audits. These files are not retrieval truth.
- `agent/` and `skills/`: runtime judgement principles, not development plans.

Read the Project Guide to understand how the system currently works. Read the Roadmap and `development_plans/` to understand what should be developed next.

## 2. Directory Roles

- `agent/`: judgement principles. The main file is `agent/orchestration.md`; it tells the agent how to combine capabilities without fixed trigger rules.
- `skills/`: capability habits. These are instruction documents read by the agent, not executable plugins by themselves.
- `knowledge_base/`: trusted project knowledge: character cards, faction cards, glossary, timelines, chapter plans, knowledge boundaries, information debts, foreshadowing, source registry, canon layer policy, and manuscript status.
- `retrieval/`: derived search and relation caches. These are not edited by hand.
- `context_packs/`: generated context packages for a specific question. Generated packs are temporary.
- `tools/novel_assistant/`: Python tools for rebuilding indexes, querying relations, assembling context, syncing confirmed canon, checking isolation, and preparing reports.
- `reports/`: temporary reports and workbench output. It is excluded from retrieval truth.
- `development_plans/`: future development plans, also excluded from retrieval truth.
- `evaluation/`: regression prompts or test material, not runtime knowledge.
- `workflows/`: older workflow references. Runtime behaviour should follow `agent/` and `skills/`.

## 2.1 Current Development Records

Current development documents worth tracking:

- `development_plans/wiki_automation_and_projection_v1.md`: implemented Wiki-first automation, persistence inbox, Wiki projection, and maintenance-report track.
- `development_plans/assistant_usability_audit_2026_06_01.md`: latest practical usability audit, covering thin Wiki coverage, noisy manuscript candidates, broad creative retrieval, `style_lint.py` limits, the former offline-only historical workbench, uneven skill tooling, and generated-detail accountability.
- `development_plans/reference_workbench_v1.md`: V1 boundary for general reference support across history, modern reality, science fiction, professional procedure, pure worldbuilding mechanisms, temporary source ledgers, synthesis reports, and confirmed persistence.
- `development_plans/historical_workbench_v1.md`: superseded compatibility note for the earlier historical workbench.

## 3. Canon And Source Authority

The project uses two related ideas:

- `canon_status`: what kind of material this is: `stable`, `current_draft`, `outline_draft`, `planned`, `reference`, `temporary`, and so on.
- `source_authority`: how strongly a source should constrain judgement: `hard_canon`, `accepted_manuscript`, `working_draft`, `derived_candidate`, `reference`, or `superseded`.

The policy lives in `knowledge_base/canon_layers.json`.

Practical meaning:

- Stable setting, character baseline, faction definition, terminology, and confirmed relationship constraints are strong boundaries.
- Current manuscript continuity is real for the current draft, but it remains revisable if the draft changes.
- Outline beats and future plans are creative material, not hard law.
- Historical references enrich mechanism and texture, but become canon only after author confirmation.
- Brainstorming, diagnostics, samples, generated context packs, and reports stay temporary.

## 4. Skills Are Judgement Modules, Not Prompt Decorations

The files under `skills/*/SKILL.md` define how an agent should think when a problem calls for that capability. They are not just wording templates. They also do not execute automatically by themselves; the active agent reads and applies them.

Skill judgement should follow `LANGUAGE_POLICY.md`: creative diagnosis and author-facing explanations use Chinese when the author is working in Chinese; machine-facing ids, fields, commands, and caches use English; historical lookup may use English sources but should return usable Chinese writing judgement.

Current skills:

- `project_context_retrieval`: finds only the context and counterevidence that can change a creative judgement.
- `creative_direction_brief`: compares mature story directions by cause, consequence, pressure, page material, aesthetic effect, and future space.
- `continuity_logic_check`: tests whether knowledge, motive, timing, resources, pressure, capability, and consequence make a page believable.
- `historical_reference_check`: uses historical and material-culture mechanisms as imagination resources, not only correctness filters.
- `reference_workbench`: uses Codex web lookup plus temporary source ledgers to turn external or internal reference into traceable mechanisms, confidence, boundaries, and prose material across history, modern reality, science fiction, professional procedure, and worldbuilding.
- `historical_workbench`: compatibility name for history/material-culture reference work.
- `detail_accountability`: makes conspicuous AI-generated or emphasized details carry real existence weight instead of merely plausible texture.
- `character_voice_alignment`: aligns dialogue, silence, reaction, and status behaviour with relationship, knowledge, risk, and scene function.
- `narrative_execution_review`: reviews whether prose performs its intended narrative function. `style_lint_review` is only an obsolete compatibility name.
- `prose_sample_generation`: drafts temporary prose after function and boundaries are clear, then internally repairs common AI-writing habits.
- `canon_sync_after_approval`: writes confirmed canon into `knowledge_base/` only after explicit approval or an unambiguous correction.

Important boundary: the skills are meant to shape professional judgement. They should not become checklists that the agent prints back to the author.

## 5. Normal Agent Workflow

For a normal writing question, the intended path is:

1. Read `agent/orchestration.md`.
2. Infer the page problem: what the scene, plan, passage, or sample is trying to do.
3. Select only the relevant skills.
4. Retrieve context only when it can change the judgement.
5. Treat retrieved material as evidence, not as the answer.
6. Compare or diagnose the few possibilities that matter.
7. Keep temporary reasoning in the conversation.
8. Write into `knowledge_base/` only when the author explicitly confirms a stable detail or gives an unambiguous correction.

The author should not need to say "use continuity skill" or "run graph query". Natural requests are expected.

## 6. Knowledge Base

`knowledge_base/` is the main durable knowledge layer.

Important files and folders:

- `entities.json`: entity dictionary for names, aliases, factions, locations, and terms.
- `characters/*.json`: character baselines, voice notes, scene rules, and volume state.
- `factions/factions.json`: faction identity, logic, position, and planned usage.
- `glossary/glossary.json`: stable terms and usage constraints.
- `chapter_plans/`: chapter functions and planned positions.
- `timelines/` and `timeline_positions/`: event order and chapter-level state.
- `knowledge_boundaries/`: who knows, does not know, misreads, or underestimates what.
- `foreshadowing/`: information debts, planted details, reader knowledge, and payoff risks.
- `info_debts/`: open information obligations.
- `sources.json`: source registry and source status.
- `manuscript_status.json`: explicit status for manuscript files that may be extracted into the graph.

`knowledge_base/` should remain compact. It should contain durable facts and useful boundaries, not every idea generated in conversation.

## 7. Retrieval Layers

The retrieval system is hybrid and layered.

### 7.1 Canon Relation Assertions

Tool:

```powershell
python .\novel_assistant\tools\novel_assistant\build_canon_relations.py
```

Outputs:

- `retrieval/index/canon_assertions.jsonl`
- `retrieval/index/canon_assertions.json`

This layer rebuilds precise assertions from trusted knowledge files. It is good for stable/current boundaries: character facts, faction facts, known information, chapter references, source links, and planned material with status attached.

It is not edited by hand.

### 7.2 Search Index

Tool:

```powershell
python .\novel_assistant\tools\novel_assistant\build_index.py
```

Output:

- `retrieval/index/search_index.json`

This chunks trusted source files from `config.json` `source_roots`, excluding tools, skills, reports, generated packs, vector caches, evaluation files, and development plans.

It supports:

- keyword and Chinese n-gram matching;
- entity and alias matching;
- tag and path weighting;
- context-pack assembly.

### 7.3 Story Graph

Tools:

```powershell
python .\novel_assistant\tools\novel_assistant\build_story_graph.py
python .\novel_assistant\tools\novel_assistant\story_graph_query.py "自然语言问题"
```

Outputs:

- `retrieval/index/story_graph_nodes.jsonl`
- `retrieval/index/story_graph_edges.jsonl`

This is the derived relationship graph. It contains nodes such as:

- character;
- location;
- faction;
- object;
- practice;
- term;
- chapter;
- event.

It contains edges such as:

- `appears_in_chapter`;
- `located_at`;
- `met_or_interacted_with`;
- `works_at`;
- `member_of`;
- `family_or_household_of`;
- `delivered_to`;
- `owns_or_holds`;
- `depends_on`;
- `threatens`;
- `knows`;
- `does_not_know`;
- `misreads`;
- `publicly_observed`;
- `rumored_about`;
- `uses_practice`;
- `constrained_by`;
- `source_mentions`.

The graph is built from structured knowledge files first. It can also extract conservative candidates from manuscript files listed in `knowledge_base/manuscript_status.json` when their `graph_policy` allows it.

Current manuscript extraction uses general Chinese structure patterns:

- household/profession relation: `X的儿子`, `X的女儿`, `X的学徒`, `X的侄女`, and similar relation words;
- repeated public practice: short labels ending in `日`, such as a locally named recurring day;
- object candidates: labels ending in object/document/container words such as `箱`, `袋`, `包裹`, `信封`, `文书`;
- workplace/location candidates: labels ending in common place suffixes such as `铺`, `店`, `馆`, `坊`, `诊所`, `驿站`;
- delivery/location candidates only when the local wording supports an action such as moving or sending an object to a named place.

The extraction code currently does not contain project-specific terms such as `铁匠`, `布莱克`, `邮差`, `托比`, `抑制药剂`, or `第一章异常包裹`. It is intentionally conservative: if a line uses only a pronoun or the relationship is too implicit, the graph may omit the edge rather than harden a guess.

Graph candidates from current draft are support evidence, not canon. They carry `source_authority`, `canon_status`, `source_path`, `source_field`, `confidence`, and `node_status`.

### 7.4 Vector Layer

Tools:

```powershell
python .\novel_assistant\tools\novel_assistant\build_vector_manifest.py
python .\novel_assistant\tools\novel_assistant\build_vector_index.py
python .\novel_assistant\tools\novel_assistant\vector_search.py "自然语言问题"
```

Current backend:

- `vector_backend`: `local_hashing`
- output: `retrieval/vector_index/local_hash_index.json`

This is not a full semantic embedding store. It is a lightweight, rebuildable interface layer that proves the boundary and query path. Future Chroma, LanceDB, or Qdrant integration should read from `vector_manifest.json` or `search_index.json` and remain a cache, not a truth source.

Vector recall is only supplemental. It comes after relation graph, exact entity/alias recall, tags, and keyword search.

## 8. Context Packs

Tool:

```powershell
python .\novel_assistant\tools\novel_assistant\context_pack.py "自然语言问题" --mode scene --use-vector
```

Purpose:

- assemble source excerpts relevant to a question;
- include relationship graph hits when available;
- include canon boundaries and source status;
- group material by standing: strong boundaries, current manuscript/page state, variable space, planning material, reference material, and voice/style;
- optionally supplement with vector recall.

Generated packs go under `context_packs/generated/`. They are temporary and excluded from retrieval truth.

Mode labels such as `scene`, `continuity`, or similar are retrieval hints. They should not become visible rigid workflows.

## 9. Creative Brief And Other Preparation Tools

`creative_brief.py`

- prepares non-persistent material for open creative questions;
- prints to terminal only;
- uses the same material-tier ordering as context packs so future outlines remain visible as planning material without dominating local page judgement;
- should not create decision packs by default.

`impact_analysis.py`

- identifies affected materials for a proposed change;
- does not decide whether the change is good.

`info_debt_report.py`

- summarizes information debts and payoff state;
- does not rewrite the story.

`voice_lookup.py`

- retrieves voice and character cues;
- does not reduce voice to catchphrases.

`style_lint.py`

- scans surface prose issues such as repeated phrases or explanatory handles;
- is only a bottom-layer scanner for `narrative_execution_review`.

`reference_workbench.py`

- `prepare` creates a temporary reference workbench, search questions, and a source-notes template;
- `prepare --question-packet ...` can read an optional `detail_support_question` packet from `detail_accountability.py`;
- `source add/list/clear` manages a temporary inspected-source ledger and can mark source standing as `external_reference`, `project_canon`, `project_draft`, or `design_premise`;
- the active agent uses Codex web lookup to inspect reliable sources;
- `synthesize` turns inspected source notes into a temporary source ledger, confidence, mechanisms, gaps, adaptation boundaries, and prose entry points;
- the tool itself does not browse or write to the knowledge base; every output remains temporary until the author confirms it.

`historical_workbench.py`

- compatibility wrapper around `reference_workbench.py`;
- defaults to the history/material-culture domain;
- preserves legacy commands and report paths under `reports/historical_workbench/`.

`detail_accountability.py`

- prepares a temporary generated-detail accountability report;
- scans prose, samples, or notes for objects, marks, customs, procedures, documents, professional tools, and historical-looking details that may read as world promises;
- looks for Wiki, canon relation, entity dictionary, and indexed-source support;
- suggests formalizing, downshifting, replacing, or removing candidates, without writing to the knowledge base;
- emits optional `detail_support_question` packets so another capability can reuse the local problem shape without creating a fixed workflow.

`canon_sync.py`

- routes and applies confirmed canon updates into JSON files under `knowledge_base/`;
- refuses writes without explicit confirmation flags;
- rebuilds derived layers after a successful sync.

`validate_isolation.py`

- checks that tools, skills, reports, generated packs, evaluation files, development plans, and vector caches have not leaked into retrieval truth.

`rebuild_all.py`

- rebuilds canon assertions;
- rebuilds the story graph;
- rebuilds the search index;
- rebuilds the vector manifest;
- rebuilds the local vector cache.

## 10. Persistence Rules

Do persist:

- confirmed setting rules;
- durable character baselines;
- faction definitions;
- terminology;
- confirmed relationship constraints;
- accepted/current manuscript status;
- explicitly approved source records or world mechanisms.

Do not persist by default:

- brainstorming;
- candidate outlines;
- historical one-offs;
- diagnostics;
- prose samples;
- generated dialogue;
- temporary context packs;
- reports;
- unchosen options;
- review findings.

The intended rule is: the system may help generate and test ideas freely, but it only hardens what the author confirms.

## 11. Current Implementation Limits

The system is useful but not complete.

- Wiki page coverage is still thin; many major characters, factions, locations, terms, and mechanisms still need readable pages.
- Skills depend on the active agent applying them. They are not an autonomous scheduler.
- The relation graph is conservative. It can miss implicit pronoun-based relationships.
- Derived manuscript extraction can still produce duplicate or low-quality candidates. These remain review evidence, not confirmed facts.
- Broad creative queries can over-retrieve future outline material and need stronger ranking/status separation.
- The local vector cache is not true semantic embedding yet.
- Historical workbench is not a live web research agent. Online historical verification must be done by the active agent using reliable sources.
- `style_lint.py` is only a sentence-level scan and does not represent full narrative execution review.
- A graph edge is evidence to inspect, not proof of contradiction.

These limits are intentional enough to avoid hardening unconfirmed material, but they also mean the assistant must still exercise judgement instead of trusting a script.

Another important boundary is generated-detail responsibility. The system should encourage vivid invention, but a conspicuous object, mark, custom, phrase, procedure, or historical-looking detail needs cause, users, social mechanism, material condition, provenance, historical analogy, or later consequence. `detail_accountability.py` can now surface these candidates and look for support; the agent still decides whether to formalize, downshift, replace, or remove them.

`detail_accountability.py`, `reference_workbench.py`, and `historical_workbench.py` now interoperate through optional question packets. This is not orchestration: a packet only preserves the local question around a detail. The agent still decides whether to use external reference lookup, world design, narrative payoff analysis, prose downtoning, deletion, or no further tool work.

## 12. Maintenance Commands

After confirmed canon edits:

```powershell
python .\novel_assistant\tools\novel_assistant\rebuild_all.py
```

To check isolation:

```powershell
python .\novel_assistant\tools\novel_assistant\validate_isolation.py --json
```

To query the story graph:

```powershell
python .\novel_assistant\tools\novel_assistant\story_graph_query.py "莱恩和维克多当前知道什么"
```

To assemble a context pack:

```powershell
python .\novel_assistant\tools\novel_assistant\context_pack.py "莱恩、维克多、托比收到异常包裹后会怎么对话" --mode scene --use-vector
```

To run a temporary reference workbench:

```powershell
python .\novel_assistant\tools\novel_assistant\reference_workbench.py prepare "科幻小说里轨道殖民地的日常消息延迟如何影响市井生活" --domain science
python .\novel_assistant\tools\novel_assistant\reference_workbench.py source add --title "来源标题" --url "https://..." --support-role external_reference --note "来源实际支持什么" --mechanism "可入文机制" --limit "适配边界"
python .\novel_assistant\tools\novel_assistant\reference_workbench.py synthesize "科幻小说里轨道殖民地的日常消息延迟如何影响市井生活"
python .\novel_assistant\tools\novel_assistant\historical_workbench.py prepare "文艺复兴早期小镇固定邮路如何影响市井生活"
python .\novel_assistant\tools\novel_assistant\historical_workbench.py synthesize "文艺复兴早期小镇固定邮路如何影响市井生活" --sources-json "source_notes.json"
```

To audit conspicuous details for support:

```powershell
python .\novel_assistant\tools\novel_assistant\detail_accountability.py "第一卷/正文/01_石桥镇.md"
```

### Detail/History Interoperability Commands

```powershell
python .\novel_assistant\tools\novel_assistant\detail_accountability.py "第一卷/正文/01_石桥镇.md" --handoff-json "novel_assistant/reports/detail_accountability/detail_support_questions.json"
python .\novel_assistant\tools\novel_assistant\reference_workbench.py prepare --question-packet "novel_assistant/reports/detail_accountability/detail_support_questions.json"
python .\novel_assistant\tools\novel_assistant\historical_workbench.py prepare --question-packet "novel_assistant/reports/detail_accountability/detail_support_questions.json"
python .\novel_assistant\tools\novel_assistant\historical_workbench.py prepare --question-packet "novel_assistant/reports/detail_accountability/detail_support_questions.json" --detail "邮差日"
```

## 13. How To Judge Whether The Code Logic Is Reasonable

The current architecture is reasonable if these boundaries remain true:

- source Markdown/JSON/YAML always outranks generated caches;
- temporary creative material does not enter `knowledge_base/`;
- retrieval output carries source status and does not hide whether a detail is stable, draft, planned, or derived;
- graph extraction stays generic and conservative rather than case-coded;
- normal creative requests do not require the author to name scripts;
- scripts prepare evidence, while the agent still performs creative judgement.

If a future change violates these boundaries, it is probably making the assistant look more automated while making the writing system less trustworthy.
