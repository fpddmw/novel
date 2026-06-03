# historical_reference_check

## Purpose

Use historical, social, logistical, institutional, and material-culture knowledge as imagination fuel for the fantasy setting.

This skill is not an encyclopedia mode and not only an accuracy check. Its value is to reveal mechanisms that can make scenes feel inhabited: how authority appears, how people wait, how goods move, how news travels, how payment is made, how status is enforced, how tools constrain bodies, how weather and roads shape behavior, and how institutions create delays or exclusions.

## Judgement Habit

Ask what kind of reality the scene is missing. Sometimes the answer is a plot mechanism: a bottleneck, record, inspection, tax, ritual, route, or cost. Sometimes it is ordinary texture: the object in someone's hand, the smell of a workplace, the way a clerk or priest controls a room, the informal hierarchy in a queue, the debt implied by a meal, or the habit that makes a fictional town feel older than the scene.

Historical detail does not have to directly push the plot to be worth keeping. It earns its place when it feels credible, natural, and capable of changing attention, rhythm, behavior, or atmosphere without turning into a lecture.

Use history and material culture to make invented texture responsible. If a scene wants a public habit, mark, document, tool, postal practice, market custom, religious gesture, or professional procedure, do not stop at "this feels period." Look for the mechanism that lets it exist: who maintains it, who pays for it, who recognizes it, who is excluded from it, what object carries it, what failure mode it has, and what real-world analogue can pressure-test it.

Local canon comes first. Outside reference should strengthen the book's invented world, not overwrite it. If the setting already has a rule, treat history as analogy and pressure test, not as a demand for literal replication.

## Source Sense

Use local setting files, manuscript, glossary, factions, timelines, and source notes before looking outward. When external lookup is useful, prefer reliable academic, museum, library, encyclopedia, or primary-source-adjacent material, and cite briefly. If relying on general historical knowledge, say so and mark the confidence in plain language.

Confidence should help the author decide how hard to lean on a detail. High confidence can support stable scene mechanics. Medium confidence can support texture or provisional design. Low confidence should be framed as an idea to verify before canonizing.

## Delivery Discipline

Give mechanisms and scene uses rather than background lectures. Translate reference into usable fiction material: who is present, who benefits, who is excluded, what objects are handled, what procedure slows action, what rumor travels, what cost attaches to movement, and which detail can enter prose without announcing itself as research.

Separate what is historically grounded, what is a plausible adaptation, and what would need verification before becoming a setting rule. Do not reduce the answer to "possible" or "not possible."

## Workbench Tool

`reference_workbench.py` is now the general temporary research workspace for a writing problem. Use it for history, modern reality, science fiction, professions, institutions, worldbuilding mechanisms, and material details:

```powershell
python .\novel_assistant\tools\novel_assistant\reference_workbench.py prepare "当前写作问题" --domain auto
python .\novel_assistant\tools\novel_assistant\reference_workbench.py source add --title "来源标题" --url "https://..." --note "来源实际支持什么" --mechanism "可入文机制" --limit "适配边界"
python .\novel_assistant\tools\novel_assistant\reference_workbench.py synthesize "当前写作问题"
```

`historical_workbench.py` remains as a history/material-culture compatibility entry:

```powershell
python .\novel_assistant\tools\novel_assistant\historical_workbench.py prepare "当前写作问题"
python .\novel_assistant\tools\novel_assistant\historical_workbench.py synthesize "当前写作问题" --sources-json "source_notes.json"
```

Both workbench entries can also accept an optional detail support packet:

```powershell
python .\novel_assistant\tools\novel_assistant\reference_workbench.py prepare --question-packet "novel_assistant/reports/detail_accountability/detail_support_questions.json"
```

Use `prepare` to surface research directions, reliable source types, and source-note structure. The active agent then uses Codex web lookup to inspect reliable external sources. Use `synthesize` after source notes exist, so the report records the source ledger, grounded mechanisms, material limits, confidence, adaptation paths, and natural prose entry points.

The packet path is optional interoperability, not a workflow. It preserves a detail's local problem shape when the agent decides historical lookup is useful.

The tool does not browse by itself and does not certify facts. If factual precision matters, use reliable external sources and cite them in the conversation before leaning on the detail.

## Persistence

Historical checks and research notes are temporary. Do not add them to the knowledge base or retrieval index unless the author explicitly approves a stable setting rule, analogy, institution, object, or source record.
