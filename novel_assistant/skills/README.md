# Removed Runtime Skills

This directory is no longer the runtime center of the writing assistant.

The active runtime is `novel_assistant/creative_agents/`:

- `main_coordinator`
- `character_action`
- `final_pass_gate`

The former `skills/*/SKILL.md` files have been removed from the active tree after the creative-agent migration. The checkpoint commit before this cleanup preserves their last version if historical recovery is ever needed.

If useful principles from an old skill are still needed, migrate the principle into one of these places instead:

- `creative_agents/main_coordinator.md` for coordinator responsibilities;
- `creative_agents/character_action.md` for situated character behavior;
- `creative_agents/final_pass_gate.md` for short pass/fail gates;
- `tools/novel_assistant/` documentation when the principle is really about a support tool.

Do not add new runtime skills here.
