# reference_workbench

## Purpose

Turn external or internal reference material into usable writing evidence.

This is the general form of the old historical workbench. It is useful for historical fiction, secondary-world fantasy, modern realistic fiction, science fiction, professional procedure, institutions, material details, technology, social customs, and any conspicuous detail that needs more than "sounds plausible."

## Judgement Habit

Start from the writing problem, not from a source hunt. The useful question is usually what mechanism would let the scene exist: who maintains it, who pays for it, who recognizes it, who is excluded, what object carries it, what can fail, what changes daily behavior, and what the prose can show without explaining.

Reference material is pressure and fuel. It can deepen the invented world by offering practices, limits, objects, procedures, failure modes, costs, or social consequences. It should not become canon unless the author confirms it, and it should not flatten a fantasy or future setting into literal imitation.

## Reference Domains

Use the broadest fitting domain:

- `history`: history, material culture, institutions, logistics, customs, religion, law, trade, travel, tools.
- `modern`: current reality, contemporary institutions, platforms, legal/medical/company procedures, urban life.
- `science`: science fiction, future technology, engineering constraints, papers, standards, failure modes.
- `worldbuilding`: pure secondary-world design where real references are analogies, not requirements.
- `profession`: professional procedure, field routines, permissions, handoffs, records, and tacit work habits.

These domains are retrieval lenses, not workflows. A single problem can use several.

## Source Handling

When factual precision matters, use Codex web lookup and inspect reliable sources directly. Prefer official, academic, university, museum, archive, library, primary-source-adjacent, professional, standards, paper, or high-quality encyclopedia material according to the domain.

Record source title, URL or project path, publisher, source type, reliability, notes, mechanisms, and limits. Separate what the source supports from what the agent infers for the current story.

Also mark source standing when it matters:

- `external_reference`: inspected historical, institutional, technical, professional, or material-culture reference. It supports analogy and mechanism; it is not a world rule.
- `project_canon`: Wiki, knowledge base, glossary, character card, faction card, or confirmed setting material. It is a strong boundary for the current project.
- `project_draft`: current manuscript or draft continuity. It matters for the present version but can change if the draft is rebuilt.
- `design_premise`: a temporary premise created in the current discussion. It can be developed, but it should not be treated as settled truth.

## Tool Use

Prepare a reference brief:

```powershell
python .\novel_assistant\tools\novel_assistant\reference_workbench.py prepare "当前写作或参照问题" --domain auto
```

Add inspected sources to the temporary ledger:

```powershell
python .\novel_assistant\tools\novel_assistant\reference_workbench.py source add --title "来源标题" --url "https://..." --source-type official --support-role external_reference --reliability high --note "来源实际支持什么" --mechanism "可入文机制" --limit "适配边界"
```

For internal project material, use `--path` and `--support-role project_canon` or `project_draft`.

Review the current ledger:

```powershell
python .\novel_assistant\tools\novel_assistant\reference_workbench.py source list
```

Synthesize the ledger and any extra sources:

```powershell
python .\novel_assistant\tools\novel_assistant\reference_workbench.py synthesize "当前写作或参照问题"
```

The old `historical_workbench.py` command remains available for history/material-culture work, but new non-historical topics should use `reference_workbench.py`.

The synthesis report includes a writing-adaptation layer. Use it to distinguish:

- what the source-supported mechanism is;
- what can appear on the page as visible handles such as objects, delays, records, costs, permissions, gestures, or misreadings;
- what should stay backstage as analogy, planning support, project canon, current draft continuity, or temporary design premise.

This layer is meant to prevent research from becoming a lecture. It should help the agent turn reference into scene material while keeping source status and viewpoint access clear.

## Interoperability

`reference_workbench.py` can read a `detail_support_question` packet from `detail_accountability.py`:

```powershell
python .\novel_assistant\tools\novel_assistant\reference_workbench.py prepare --question-packet "novel_assistant/reports/detail_accountability/detail_support_questions.json"
```

This is not a pipeline. The packet only preserves the local problem shape of a detail. The agent still decides whether reference lookup, world design, narrative payoff, prose downtoning, or deletion is the right move.

## Delivery Discipline

In the visible answer, give the author mechanisms and prose entry points, not a research dump. Cite sources when external facts materially support the answer. State confidence in practical language and keep adaptation boundaries clear.

When a mechanism is useful but too large for the current viewpoint, present the visible trace rather than the whole institution. A good reference answer helps the scene choose a concrete action, object, delay, record, cost, or social reaction; it does not push every researched cause into the prose.

## Persistence

Source ledgers and reports under `reports/reference_workbench/` are temporary. They do not enter retrieval truth. They become Wiki/canon material only after explicit author confirmation.
