# Agent Skills

This directory contains independent capability documents for the writing assistant.

Skills are professional judgement habits, not prompt checklists. A skill should help the agent notice what kind of thinking the current writing problem deserves, then shape a selective response. The answer should not display every lens used internally.

The skills are not a pipeline. The agent combines only what the request needs and lets context, page function, and author intent decide the mix.

Follow `../LANGUAGE_POLICY.md`: when the author is working in Chinese, creative judgement, narrative review, character voice, prose advice, and author-facing synthesis should be Chinese. English remains appropriate for machine ids, schema fields, file names, commands, and source titles.

## Capability Library

- `project_context_retrieval`: finds the project material and counterevidence that can actually change a judgement.
- `creative_direction_brief`: turns open creative questions into causally alive story possibilities, preserving author choice.
- `reference_workbench`: turns inspected external or internal reference sources into temporary ledgers, mechanisms, confidence, limits, and prose entry points across history, modern reality, science fiction, professions, and worldbuilding.
- `historical_reference_check`: uses historical and material-culture mechanisms as imagination resources, not just accuracy tests.
- `historical_workbench`: compatibility entry for history/material-culture reference work; new non-historical topics should use `reference_workbench`.
- `continuity_logic_check`: tests whether knowledge, motive, timing, resources, pressure, and consequences make events believable on the page.
- `detail_accountability`: makes conspicuous invented details earn their visible weight through world mechanism, material grounding, character knowledge, or later consequence.
- `character_voice_alignment`: treats voice as situated action under relationship, knowledge, status, and risk.
- `prose_sample_generation`: drafts temporary prose only after the narrative function and boundaries are clear, then self-corrects obvious generated-text habits before delivery.
- `narrative_execution_review`: judges whether prose performs its intended function and identifies the few execution choices that weaken it.
- `canon_sync_after_approval`: updates canon only after explicit author confirmation and only in the smallest correct knowledge layer.

## Shared Boundary

Draft ideas, historical checks, directions, diagnostics, and samples are disposable unless the author explicitly confirms them as stable project truth. Until then, keep them in the conversation and out of `knowledge_base/`, generated retrieval material, and source indexes.

When context matters, read material status as part of the judgement: stable canon constrains contradiction, current-draft continuity constrains the existing manuscript, plans and outlines support direction without freezing it, and temporary material remains outside canon.

## Runtime Boundary

Skills do not contain regression cases, project-specific examples, or fixed trigger flows. Evaluation prompts live in the isolated evaluation area and are excluded from retrieval. Tools such as `canon_sync.py`, `continuity_candidates.py`, `reference_workbench.py`, `historical_workbench.py`, and `vector_search.py` are optional support aids; the agent decides whether they add value from the page problem and source status.

Some tools share portable preparation material. For example, `detail_accountability.py` can emit `detail_support_question` packets, and `reference_workbench.py` or `historical_workbench.py` can read them. This is not a pipeline: the packet only preserves the local problem shape so another capability can use it if the agent judges that useful. `voice_audit.py` similarly provides surface evidence for voice review; it does not decide whether a line works.

For substantial work that may need later audit, use `skill_call_log.py` to record what was actually read or run. This log is only for reviewability. It should not become a trigger list, a workflow trace, or a place to store story decisions.
