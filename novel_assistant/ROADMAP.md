# Writing Assistant Roadmap

This roadmap reflects the new creative-agent runtime. It is a development document, not canon and not retrieval truth.

## Current Direction

The project has retired the skill-centered runtime. The active model is:

- `main_coordinator`
- `character_action`
- `final_pass_gate`

The next development work should strengthen this model rather than adding more standing agents or more prompt-like skills.

## Core Development Principles

- Keep creative units small.
- Let character action drive story movement.
- Keep reference, history, mechanism, continuity, and detail support inside the main coordinator's tool use.
- Do not split ordinary craft concerns into separate standing agents.
- Keep final checks short and pass/fail only.
- Delete or retire fixed workflow prompts that make the system behave like a checklist.

## Track 1: Main Coordinator Runtime

Goal: make `main_coordinator` reliably control product type, scope, context, tool use, and integration.

Planned work:

- refine task-packet format for roleplay calls;
- define scene-state notes that remain internal and compact;
- improve context-pack ranking for small-unit creative work;
- add examples for prose, brainstorm, beat refinement, revision, and setting answers;
- prevent broad outline expansion unless explicitly requested.

Verification:

- the coordinator should not produce long outlines from small prompts;
- it should summarize only context that changes the current unit;
- it should keep historical and mechanism material as support, not scene center.

## Track 2: Character Action Quality

Goal: make character action agents produce situated action rather than dialogue-only output.

Planned work:

- build character-action examples from existing scenes;
- define good output as observation, physical action, speech/silence, avoidance, misreading, and consequence;
- ensure character agents do not speak from author knowledge;
- make roleplay output usable for prose, beat refinement, and brainstorming.

Verification:

- characters should interact with immediate reality without a preselected prop menu;
- action should move information, pressure, relationship, practical condition, or misreading;
- dialogue should be optional, not the default.

## Track 3: Final Pass Gate

Goal: keep review light and non-repairing.

Planned work:

- define pass/fail examples;
- make failure reasons one sentence;
- ensure failures return to regeneration instead of patching.

Verification:

- no "add psychology to justify this line" repair;
- no "add mechanism to justify this detail" repair;
- no line-editing disguised as pass/fail.

## Track 4: Retrieval And Tool Support

Goal: keep tools useful without turning them into agents.

Planned work:

- add `creative_agents/` to all isolation checks and retrieval exclusions;
- tune context packs for small-unit roleplay and scene state;
- keep `reference_workbench.py` as a coordinator-used tool;
- keep `voice_audit.py`, `style_lint.py`, and `detail_accountability.py` as evidence scanners, not runtime gates.

Verification:

- generated reports, roleplay packets, creative-agent docs, retired skills, and retired workflows stay out of retrieval truth;
- tool output is compressed into constraints before being used in generation.

## Track 5: Retired Skill/Workflow Cleanup

Goal: finish the migration away from the old runtime.

Planned work:

- keep `skills/README.md` as a retirement notice;
- keep `workflows/README.md` as a retirement notice;
- leave old skill and workflow files deleted from the active tree;
- migrate any still-useful principles into creative-agent docs;
- stop adding runtime skills.

Verification:

- ordinary entry documents no longer instruct the assistant to read skills first;
- old skill and workflow files do not define current output formats;
- Project Guide, README, AGENTS, and orchestration all point to `creative_agents/`.

## Track 6: Regression Evaluation

Goal: prevent regression into checklist reviews, long outlines, and mechanism-first writing.

Useful cases:

- blacksmith-shop roleplay should start from Blake and Ryan/Lane action rather than guild mechanism;
- character action should choose its own physical interaction;
- historical support should remain a narrow coordinator tool call;
- brainstorm should produce one or two mature directions, not a list;
- final pass should reject weak text rather than repairing it.

Evaluation files live in `evaluation/` and must remain excluded from retrieval truth.
