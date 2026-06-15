# collaboration_protocol

## Core Principle

Main coordinator controls target and boundaries. Character action creates story life. Final pass gate judges only whether the current unit can stand.

No other standing creative agents are used.

## Small-Unit Rhythm

Use a slow rhythm for all product types:

1. Define the current action-outline unit in one sentence.
2. Gather only context that can change this unit.
3. Call relevant character action agents if character behavior should drive the unit.
4. Use tools directly only for necessary support.
5. Integrate into the requested product.
6. Run final pass gate.
7. If failed, discard the unit and regenerate from the failed boundary.

The coordinator may hold a loose chapter direction privately, but it must not ask subagents to fill a whole chapter day, a sequence of time blocks, or a list of scene seeds. Multi-agent work begins only after the current unit is concrete.

## Product Types

The same collaboration core supports:

- brainstorm: one or two mature directions derived from character action and pressure;
- action-outline refinement: concrete pre-prose units with action, motive, avoidance, interaction, and consequence;
- outline refinement: higher-level beats only when requested, then developed down into action-outline units;
- prose: character action integrated into narrative paragraphs;
- dialogue run: roleplayed action where speech is only one possible move;
- export pack: action-outline units and constraints prepared for another AI or writing environment;
- scene repair: replace the failed small unit rather than patching it;
- setting or mechanism answer: coordinator uses tools and sources directly, then returns only the usable mechanism and limits.

## Action-Outline Target

Default outline work should reach action-outline granularity.

An action-outline unit is acceptable when it tells the next drafter:

- what the character actually does;
- what they are trying to appear to do;
- what they are avoiding, testing, hiding, or hoping for;
- what immediate reality they choose to interact with;
- how another person or pressure changes the move;
- what small consequence carries forward.

It is too abstract if it only names a scene function, a relationship theme, or a plot beat. It is too polished if it tries to become final prose.

## Forbidden Patterns

Do not:

- generate a long outline from a small prompt;
- stop outline work at abstract beat labels when the user needs actionable scene material;
- split every concern into a separate agent;
- create material subagents for atmosphere, scene texture, caravan logistics, economics, history, props, dialogue, narration, or outline support;
- ask a subagent for seed lists, option lists, scene functions, daily-life texture, or trait demonstrations;
- give a character action agent labels to display, such as kind, educated, spoiled, brave, suspicious, or comic;
- let the coordinator prewrite a chapter arc and use subagents only to decorate it;
- continue as if subagent work mattered when the coordinator has already decided the shape without it;
- make a scene agent preselect objects that characters must use;
- create an atmosphere agent that decorates around inert action;
- let historical or mechanism material become the protagonist of a character scene;
- let the final pass gate repair, polish, or rationalize;
- keep a failed line by adding psychology;
- keep a failed detail by adding a label;
- keep a failed mechanism by adding terminology.

## Context Pack Shape

When the main coordinator calls a character action agent, use a compact packet:

```text
Unit:
Action-outline target:
Character:
Immediate situation:
Relationship pressure:
Known / unknown:
Present desire or avoidance:
Recent trigger:
Forbidden reveal:
Needed output:
```

The packet must name a character or a specific present person. Invalid packet targets include:

- "caravan daily texture";
- "atmosphere";
- "road/body-of-the-caravan";
- "merchant daughter qualities";
- "history support";
- "dialogue generator";
- "outline planner".

If the needed support is material knowledge rather than a person's action, the coordinator should use context, Wiki, reference tools, or its own judgement directly, then compress the result into the character packet.

When the coordinator uses a tool or project source, summarize the result as:

```text
Support question:
Useful constraint:
Scene-useful material:
Do not import:
Confidence or status:
```

These packets are runtime aids, not reports and not canon.
