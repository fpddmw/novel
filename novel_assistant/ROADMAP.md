# Writing Assistant Development Roadmap

This document records future development directions for the local writing-assistant layer. It is a planning document, not canon, not a skill, and not retrieval truth.

The assistant's target is not to become an autonomous novelist. Its job is to help the author decide faster by finding the right project material, exposing continuity pressure, checking historical mechanisms, comparing creative possibilities, and drafting temporary samples only when useful.

Detailed track plans now live in `novel_assistant/development_plans/`. Use this roadmap as the overview and the track files for implementation details and acceptance tests.

Related planning documents:

- `development_plans/wiki_automation_and_projection_v1.md`: implemented Wiki-first automation and projection track.
- `development_plans/assistant_usability_audit_2026_06_01.md`: current usability audit and practical gaps discovered through testing.

## Current Diagnosis

The present system has a useful skeleton:

- Markdown/JSON/YAML remain trusted source files.
- `knowledge_base/` separates characters, factions, timelines, knowledge boundaries, foreshadowing, terms, voice, and chapter planning.
- `build_canon_relations.py` creates a derived relation assertion layer.
- `context_pack.py` assembles temporary context packs.
- `reference_workbench.py`, `historical_workbench.py`, `continuity_candidates.py`, `canon_sync.py`, and vector-cache tools exist as support utilities.

The weak points are now clear:

- The Wiki source layer works, but the current page coverage is still too thin for the assistant to rely on it as the main long-form knowledge surface.
- Relation extraction does not yet capture enough relation-bearing material, such as casual contacts, households, professions, public customs, institutional encounters, and repeated practices.
- Manuscript-derived candidates can be useful, but the current extraction still produces noise and must stay candidate-only until reviewed or confirmed.
- Chinese retrieval is too crude for natural writing questions. Long Chinese questions can miss the concrete nodes they are asking about.
- Broad creative questions can over-recall future outline material and make the assistant follow planning inertia instead of exploring local page possibilities.
- The current vector cache is only a lightweight lexical/hash supplement. It is not a semantic memory and does not understand relationships by itself.
- `style_lint.py` is only a surface scanner. It cannot replace narrative execution judgement about page function, rhythm, pressure, and generated-prose habits.
- Canon sync routing is advisory, but not yet strong enough to locate the smallest correct source file for confirmed author corrections.
- Reference support now has a Codex-web bridge: `reference_workbench.py` prepares research questions, collects inspected sources into a temporary ledger, and can synthesize source notes. `historical_workbench.py` remains as a history/material-culture compatibility entry.

The latest author preference update also adds a design-accountability requirement: generated texture should stay inventive, but conspicuous details must be made real through world mechanism, material condition, provenance, user, cost, or later consequence. If a detail cannot earn the attention the prose gives it, it should be removed before delivery rather than kept as vague atmosphere.

Initial infrastructure now exists for this requirement: `detail_accountability.py` can produce a temporary report of conspicuous detail candidates, their available support, and optional `detail_support_question` packets. `detail_accountability` is available as a runtime skill. This is still a support layer, not an automatic canon decision.

## Design Principle

Do not solve creative writing by freezing more rules into skills.

Skills should remain judgement habits. The infrastructure should do the mechanical work:

- find relevant manuscript and knowledge material;
- distinguish stable canon, current draft, planned material, reference, and temporary discussion;
- expose relationship nodes and hidden dependencies;
- retrieve evidence across files;
- support online research when historical precision matters;
- sync only explicit author confirmations into trusted source files.

## Development Track 1: Relationship Graph V2

Goal: build a derived story-world graph that lets the assistant follow relationships, institutions, places, repeated practices, and social consequences.

This is the most important next step. A vector store can recall similar text, but it cannot reliably answer "who is connected to whom, through what role, at what chapter, with what knowledge state" unless those relationships are extracted into structured edges.

Planned work:

- Extend `build_canon_relations.py` to emit relation assertions from:
  - `meets_or_interacts`;
  - chapter locations;
  - profession or role mentions;
  - household or family terms;
  - public customs and repeated practices;
  - institution-member, institution-target, and institution-location links;
  - object ownership, delivery, custody, and access;
  - character knowledge and misbelief states already present in knowledge-boundary files.
- Create derived nodes for important uncatalogued entities. These should be marked as derived, not stable canon, until confirmed.
- Add edge metadata:
  - `canon_status`;
  - `canon_layer`;
  - `source_path`;
  - `source_field`;
  - `chapter`;
  - `confidence`;
  - `node_status` such as `confirmed`, `derived`, `ambiguous`, or `needs_author_confirmation`.
- Keep trusted source files as the authority. The graph is always rebuildable.

Suggested first storage format:

- JSON/JSONL graph files under `novel_assistant/retrieval/index/`.
- Optional later SQLite or DuckDB mirror for faster querying.
- A heavy graph database is not needed until queries become too slow or multi-project work appears.

Implementation verification:

- The implementation should expose rebuildable graph outputs, a query entry point, source-status metadata, and enough diagnostics for a later review session to design independent tests.

## Development Track 1A: Wiki Coverage And Detail Accountability

Goal: make the Wiki layer dense enough to support ordinary creative judgement without turning every generated idea into hard canon.

Planned work:

- Add high-value Wiki pages for major characters, factions, places, terms, and durable world mechanisms that are frequently retrieved.
- Migrate rich legacy JSON/Markdown material into readable Wiki pages where long-form context matters.
- Keep generated prose details out of canon unless the author confirms them and the supporting mechanism is clear.
- When a generated detail is confirmed, sync not only its label but also the reason it exists: who uses it, how it works, where it came from, what it costs, or what later meaning it carries.
- Use `wiki_maintenance.py` to track missing pages, alias drift, and candidate material needing review.
- Use `detail_accountability.py` to inspect generated samples or manuscript passages for details that look like world promises before they harden into Wiki, glossary, foreshadowing, or information-debt entries.

Implementation verification:

- The maintenance report should show fewer high-priority entities without Wiki pages.
- Context packs for major creative questions should retrieve useful Wiki pages before broad outline chunks.
- Confirmed high-weight details should have mechanism-bearing Wiki or knowledge-card support, not only a glossary label.

## Development Track 2: Chinese Retrieval V2

Goal: make natural Chinese writing questions retrieve concrete material instead of generic outline chunks.

Planned work:

- Add Chinese 2-4 character n-grams for retrieval scoring.
- Add exact phrase bonuses for entity aliases, relation-node names, chapter titles, and quoted terms.
- Boost relation nodes and current manuscript passages over broad outline material when the query is about a concrete continuity question.
- Penalize generic planning chunks when concrete evidence exists.
- Make `context_pack.py` show why a result was retrieved: entity hit, relation hit, phrase hit, tag hit, or vector supplement.

Implementation verification:

- The implementation should show retrieval reasons and allow independent spot checks without hard-coding expected user questions.

## Development Track 3: Context Pack V2

Goal: turn context packs from "retrieved excerpts" into "judgement material packs".

Planned output sections:

- Hard boundaries: stable setting, character baseline, faction definition, terminology.
- Current draft continuity: written manuscript and current chapter state.
- Planning material: outline and chapter plan, visibly marked as non-binding.
- Relationship graph: nodes and edges relevant to the question.
- Knowledge state: who knows, does not know, or misreads what at this point.
- Historical research need: whether the question requires external checking.
- Missing material: what could not be found but may matter.

The context pack should not decide the answer. It should give the agent the right evidence and status boundaries so the agent can reason well.

## Development Track 4: Online Historical Research Loop

Goal: make historical support genuinely useful for writing, not just plausible-sounding texture.

Initial infrastructure now exists. `reference_workbench.py prepare` creates search questions and a source-notes template across history, modern reality, science fiction, profession/procedure, and worldbuilding domains. `reference_workbench.py source add/list/clear` manages inspected-source ledgers, and `synthesize` turns source notes into a temporary source ledger, confidence, grounded mechanisms, gaps, adaptation boundary, and prose entry points. It can also read optional `detail_support_question` packets from `detail_accountability.py`, preserving the local problem shape of a conspicuous detail without forcing a skill chain. `historical_workbench.py` remains as a compatibility wrapper for history/material-culture work.

The next upgrades should improve source-note quality, source deduplication, and report-to-prose integration. The boundary stays the same: the report supports discussion and drafting, but does not become Wiki/canon until the author confirms a mechanism, custom, institution, object, technology constraint, or source record.

Implementation verification:

- The workflow should make source links, confidence, and adaptation boundaries visible when web research is used.

## Development Track 5: Canon Sync V2

Goal: when the author confirms a hard fact, the assistant should maintain the source files with minimal friction.

Planned work:

- Make `canon_sync.py route` consult context retrieval and the relationship graph before suggesting target files.
- Support derived-node promotion into stable entities when confirmed.
- Add dry-run diff output before writing.
- Support common field operations for JSON knowledge cards without requiring manual path knowledge.
- Rebuild derived layers after confirmed edits.
- Verify that the newly confirmed fact can be retrieved after rebuild.

Implementation verification:

- The tool should support dry-run review, minimal source edits, rebuild, and post-sync retrieval checks.

## Development Track 6: Real Vector/RAG Layer

Goal: add semantic recall after the relationship graph and keyword/entity retrieval are reliable.

The current vector cache is intentionally small and replaceable. More content alone will not solve the main problem. The retrieval shape matters more than volume.

Recommended order:

1. Stabilize source chunking and relation graph extraction.
2. Keep `vector_manifest.json` as the rebuildable input boundary.
3. Add real embeddings with a local store:
   - Chroma for the fastest prototype;
   - LanceDB for a local file-based store;
   - Qdrant if multi-project or service-style querying becomes useful.
4. Store only trusted sources and confirmed knowledge cards.
5. Exclude reports, generated context packs, samples, workflows, tools, and evaluation prompts.
6. Keep vector hits as supplements. They do not override source status or relation graph evidence.

Useful vector content:

- manuscript chunks;
- stable setting sections;
- character and faction cards;
- glossary and source notes;
- confirmed voice/style samples;
- derived relation assertions as searchable text, if clearly marked derived.

Not useful as vector truth:

- brainstorming;
- temporary research briefs;
- sample prose;
- review reports;
- skill instructions;
- tool output;
- evaluation prompts.

## Development Track 7: Selective Story-World Simulation

Reference project: MiroFish describes a multi-agent prediction engine that extracts seed material, builds GraphRAG, generates personas, runs simulations, and uses a report agent for post-simulation interaction.

This project can borrow the shape, but should not copy the scale.

For novel writing, the useful version is not a massive swarm simulation. It is a selective story-world simulation:

- build a story-world graph from the manuscript and knowledge base;
- create temporary character agents only for the scene or decision being tested;
- give each character only their current knowledge, motives, resources, relationships, and social pressure;
- run a short interaction or decision simulation;
- report likely actions, surprising alternatives, and continuity risks;
- discard the simulation unless the author confirms a result.

Possible tools:

- `scene_simulate.py`: temporary role-state simulation for a proposed scene.
- `character_state_pack.py`: build a character's local knowledge and motive packet at a chapter position.
- `social_pressure_map.py`: list which institutions, rumors, costs, and relationships press on a character.
- `simulation_report.py`: summarize what changed, what was plausible, and what requires canon confirmation.

Implementation verification:

- The simulation layer should expose character-state inputs, source status, and discarded temporary output boundaries for independent review.

## Development Track 8: Regression Evaluation

Goal: prevent the assistant from regressing into formulaic advice.

Evaluation prompts should stay in `novel_assistant/evaluation/` and must not be indexed.

Useful regression cases:

- distinguishing daily-life establishment from suspense escalation;
- following a relationship node across chapters;
- checking public knowledge consequences of repeated medicine delivery;
- checking historical plausibility with sources;
- preventing AI prose from becoming static description plus transition;
- detecting conspicuous generated details that need design support or removal;
- allowing creative alternatives to challenge outline material without treating them as canon.

## Suggested Implementation Order

1. Wiki Coverage And Detail Accountability.
2. Relationship Graph V2.
3. Chinese Retrieval V2.
4. Context Pack V2.
5. Reference Research Loop.
6. Canon Sync V2.
7. Real Vector/RAG Layer.
8. Selective Story-World Simulation.
9. Regression Evaluation expansion.

The reason is practical: if retrieval and relationship extraction are weak, later vector or simulation layers will only amplify weak evidence. The assistant must first learn to find the right material.

## MiroFish-Inspired Boundary

MiroFish is useful as a reference for architecture vocabulary:

- seed extraction;
- graph building;
- GraphRAG;
- persona or agent configuration;
- simulation;
- report-agent interaction.

For this novel workspace, the equivalent should be smaller:

- seed materials are manuscript and confirmed knowledge cards;
- graph building is the derived relationship layer;
- persona generation is temporary character-state packaging;
- simulation is short scene or decision testing;
- the report agent is the writing assistant's answer in conversation.

The project should avoid building a full autonomous world simulator until the knowledge graph, retrieval, and historical research loop are reliable.
