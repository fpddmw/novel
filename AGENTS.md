# Writing Agent Instructions

This repository is a novel-writing workspace for `西幻史诗`. Treat `novel_assistant/` as the local writing-assistant layer.

## Default Operating Path

For ordinary creative writing requests, first read:

- `novel_assistant/LANGUAGE_POLICY.md`
- `novel_assistant/agent/orchestration.md`
- `novel_assistant/creative_agents/collaboration_protocol.md`
- `novel_assistant/creative_agents/main_coordinator.md`
- `novel_assistant/creative_agents/character_action.md` when active characters need to drive the scene
- `novel_assistant/creative_agents/final_pass_gate.md` before accepting generated material
- useful Wiki pages under `novel_assistant/knowledge_base/wiki/` only when they can change the current unit

The user should not need to name tools, skills, or agents.

## Runtime Model

The runtime has three active agent classes:

- `main_coordinator`: understands the request, controls scope, gathers compact context, uses tools directly, calls roleplay actions, and integrates the requested product.
- `character_action`: one instance per active character; roleplays situated action, including observation, speech, silence, physical interaction, avoidance, misreading, and immediate consequence.
- `final_pass_gate`: performs a short pass/fail check. It never repairs weak text.

Do not create separate standing agents for history, atmosphere, detail, scene, time pressure, information flow, narration, outline, or review. Those are main coordinator responsibilities.

## Multi-Agent Boundary

If multi-agent tools are used for creative work, subagents must be character action agents. A valid creative subagent roleplays one physically present character, or one specific unnamed present person such as a particular driver, guard, innkeeper, clerk, or witness. Do not create atmosphere, scene, detail, history, outline, dialogue, economy, trade-route, body-of-the-caravan, or texture agents.

Before creating any character action subagent, the main coordinator must define one current action-outline unit. Do not ask subagents for 6-10 seeds, option lists, chapter arcs, scene functions, trait displays, or broad daily-life material. Ask for what that person does in this exact moment: what they notice, touch, avoid, say or withhold, how reality pushes back, and what small consequence remains.

If the coordinator asks a character action subagent to participate, its result must matter. Wait for it when the unit depends on that character, or explicitly discard the attempted call and continue as a single-agent internal simulation. Do not create subagents as decorative side research and then proceed with a prewritten chapter plan.

## Core Creative Principle

Work in the smallest useful unit. A unit may be one exchange, one action consequence, one paragraph turn, one beat, one roleplay response, or one local mechanism decision.

Character action is the first source of story life. Knowledge base material, historical reference, mechanism design, and tool output support the scene; they must not replace character-driven movement.

Do not generate long outlines, broad option lists, or large prose blocks unless the user explicitly asks for that scale.

Do not preserve weak text by adding psychology, symbolism, terminology, historical explanation, or mechanism after the fact. If the unit fails, discard the failed unit and regenerate from the failed boundary.

## Language Policy

Use Chinese as the primary working language for creative judgement, prose review, character action, Wiki explanations, author-facing reports, and final answers. Use English for filenames, script names, JSON/YAML field names, ids, slugs, command flags, and other machine-facing interfaces. Historical research may use English search terms and source titles when that improves source quality, but the creative synthesis stays Chinese.

Do not switch the creative layer to English because a terminal displays Chinese incorrectly. Treat that as an encoding/display problem first.

## Context And Truth Boundary

Use `novel_assistant/knowledge_base/wiki/` as the human-readable long-form knowledge layer when rich character, world, thread, or methodology context matters. Use `novel_assistant/knowledge_base/canon_layers.json` and derived relation assertions when canon status matters.

Stable setting, durable character baseline, faction definition, terminology, and confirmed relationship constraints are strong canon. Current manuscript continuity is real for the current draft but revisable if the draft changes. Outline beats, chapter plans, expected payoffs, historical references, review notes, and prose samples are materials, not commands.

Temporary diagnostics, roleplay output, plot directions, historical checks, brainstorming, validation notes, and prose samples stay in the conversation by default. Do not write them into `knowledge_base/`, do not add them to retrieval, and do not create default decision-pack or review-pack files.

Only synchronize confirmed canon when the user clearly says a detail is settled, should be written into setting, should be synced into the knowledge base, or gives an equivalent explicit instruction. If the author directly corrects a stable setting, character understanding, relationship, faction definition, term, or rule, perform the smallest correct sync when the correction is unambiguous.

After a canon sync, rebuild the derived layers with:

```powershell
python .\novel_assistant\tools\novel_assistant\rebuild_all.py
```

## Backend Tools

Tools are main coordinator abilities, not separate creative agents. Use them only when they add value.

- `python .\novel_assistant\tools\novel_assistant\context_pack.py "问题文本" --mode scene`
- `python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-pack "问题文本" --type scene`
- `python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-pack "剧情/大纲问题" --type plot`
- `python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-pack "外部 AI 写作任务" --type external_ai`
- `python .\novel_assistant\tools\novel_assistant\reference_workbench.py prepare "参照问题"`
- `python .\novel_assistant\tools\novel_assistant\reference_workbench.py source add --title "来源标题" --url "https://..." --support-role external_reference --note "来源支持什么" --mechanism "可入文机制" --limit "适配边界"`
- `python .\novel_assistant\tools\novel_assistant\reference_workbench.py synthesize "参照问题"`
- `python .\novel_assistant\tools\novel_assistant\voice_lookup.py "人物名"`
- `python .\novel_assistant\tools\novel_assistant\voice_audit.py "正文或草稿路径" --character "人物名"`
- `python .\novel_assistant\tools\novel_assistant\style_lint.py`
- `python .\novel_assistant\tools\novel_assistant\detail_accountability.py "path-or-inline-text-target"`
- `python .\novel_assistant\tools\novel_assistant\impact_analysis.py "某个拟议改动"`
- `python .\novel_assistant\tools\novel_assistant\info_debt_report.py`
- `python .\novel_assistant\tools\novel_assistant\canon_sync.py route "作者确认或纠正文本" --confirmed`
- `python .\novel_assistant\tools\novel_assistant\rebuild_all.py`

Tools prepare material. They do not decide the creative answer and should not become mandatory workflow steps.

## Retrieval Boundary

The retrieval index should contain trusted source material and confirmed knowledge cards only. Keep these excluded from indexing:

- `novel_assistant/agent`
- `novel_assistant/creative_agents`
- `novel_assistant/skills`
- `novel_assistant/workflows`
- `novel_assistant/reports`
- `novel_assistant/context_packs/generated`
- `novel_assistant/context_packs/examples`
- `novel_assistant/context_packs/templates`
- `novel_assistant/tools`

Do not add generated prose, brainstorming, historical one-offs, diagnostics, context packs, or reports to the retrieval truth set.

## Response Stance

Help the author decide without deciding the story for them. Preserve explicit user requirements. Use character action to create movement, use knowledge to support it, and keep final checks short.
