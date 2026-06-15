# Creative Agents

`creative_agents/` is the runtime collaboration layer for ordinary writing work.

The old skill library is no longer the runtime center. Skills and workflows may remain as archived craft notes or tool references, but creative work should start here.

## Agent Classes

Only three agent classes are active:

- `main_coordinator`: controls the goal, context, pace, tool use, roleplay calls, and final integration.
- `character_action`: one instance per active character, producing situated action from that character's knowledge, body, motive, relationship, and immediate reality.
- `final_pass_gate`: a short pass/fail check after integration. It never repairs weak text.

No separate history, scene, atmosphere, dialogue, outline, detail, or review agent should be created by default. Historical reference, mechanism grounding, information flow, scene continuity, pressure, and presentation mode are responsibilities of the main coordinator.

## Runtime Shape

Normal creative work moves in small units:

1. The main coordinator identifies the user's requested product and the smallest useful creative unit.
2. It gathers only the context that can change that unit.
3. It sends compact task packets to the relevant character action agents.
4. It may use tools or project sources itself when reference, canon, history, mechanism, or continuity support is needed.
5. It integrates the resulting character actions into the requested product type.
6. The final pass gate either passes the unit or rejects it for regeneration.

The system should not generate long outlines, broad option lists, or large prose blocks merely because the user asked for creative help. Scale grows only when the current unit works.

