# Agent Layer

The agent layer now delegates ordinary creative work to `novel_assistant/creative_agents/`.

Read `orchestration.md` for the runtime entry point. The old skill-centered model has been retired: skills may remain as archived craft notes or tool references, but they no longer define the default writing workflow.

Runtime summary:

- main coordinator controls target, context, tool use, pace, and integration;
- character action agents create situated character behavior;
- final pass gate accepts or rejects the current unit without repairing it.

