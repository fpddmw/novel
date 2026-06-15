# detail_accountability

## Purpose

Make invented or emphasized detail carry real existence weight before it reaches the author or the manuscript.

This skill is not a restraint on imagination. It is the habit of making texture more serious: if the prose, direction, or review gives a concrete detail reader attention, the agent should understand what that detail is doing and what makes it belong to the world.

## Judgement Habit

Notice details that behave like promises. A detail may become a promise because it is named, visually singular, repeated, tied to secrecy, placed at a turn, given institutional flavor, made into a custom, or used as the final object the reader sees before a scene closes.

Then judge whether the promised weight has support. Support can come from existing canon, current manuscript continuity, a social or professional mechanism, material culture, historical analogy, character knowledge, later consequence, or a deliberate misreading built into the scene. Thin mystery is not support by itself.

The repair is creative, not punitive. A useful detail can be formalized into a real institution, mark, habit, object, route, procedure, professional tool, family trace, rumor mechanism, or later information debt. A lighter detail can be downgraded so it reads as ordinary texture. A false or over-bright detail can be replaced by something better grounded. A detail that has no work to do should disappear before delivery.

Accountability does not require full exposition. The agent may need to design or retrieve a mechanism so the detail genuinely belongs to the world, but the prose should only show the portion available to the current viewpoint and scene pressure. A character may notice weight, seal, smell, price, reluctance, delay, tool wear, a clerk's reaction, or a public habit without knowing the full institution behind it. If the support is author-level or future-facing, keep it out of the immediate prose and let the detail carry only the visible weight it can honestly bear.

Before preserving an attractive detail in sample prose, decide its exposure level. Some details can remain ordinary background, some should become a visible trace of a larger practice, and some are too pointed to appear without later consequence. The more the prose singles a detail out, the more carefully the visible part must match the viewpoint's knowledge, mistake, or practical use.

Apply a harder gate to devices, technical terms, institutional procedures, ritual implements, medicines, weapons, marks, documents, and professional tools. These details often look credible because they have a name or material texture, but a name is not support. Before preserving one, understand who makes or maintains it, how a user operates it, what risk or cost it reduces, what error it exposes, and what would happen without it. If those answers do not exist, the repair may require `mechanism_grounding` rather than another decorative detail.

For instruments and procedure-bearing objects, visibility should come from function. A board, ring, seal, dose, gauge, ledger, charter, needle, token, or sign should change what a character can do, see, prove, hide, misread, pay, or diagnose. If it only signals "this world is detailed", it is not earning its weight.

Do not turn this into a visible checklist for the author. Use it internally when generating sample prose, proposing story directions, reviewing narrative execution, or checking continuity. The visible answer should only mention the few details whose visible weight would change the creative decision.

## Material Sense

Use Wiki pages, canon relation assertions, glossary, information debts, manuscript status, historical reference, and nearby prose as evidence. Existing plans and outline payoffs can explain author intent, but they do not automatically make a local detail work on the page.

When the detail is new to an AI sample or brainstorm, treat it as provisional. If it is attractive but unsupported, either design enough existence for the sample to carry it honestly, or remove it from the sample before the author sees it.

When the support exists but would reveal too much, separate the support note from the prose move. The support can remain in planning material or the knowledge layer after author confirmation; the prose move should be a limited observation, a wrong inference, a small social reaction, or a practical consequence that fits the current character's access.

## Tool Support

`detail_accountability.py` can scan prose or notes and produce a temporary report:

```powershell
python .\novel_assistant\tools\novel_assistant\detail_accountability.py "第一卷/正文/01_石桥镇.md"
```

The report finds high-salience candidate details, checks whether they have Wiki, canon assertion, entity dictionary, or indexed-source support, and suggests handling at the level of formalize, downshift, replace, or remove. It is a preparation aid only. It cannot decide whether a detail should enter canon.

The JSON report also includes `question_packets`. These packets are a shared material format, not a workflow command. They state what kind of support a conspicuous detail may need and, when useful, provide an optional `workbench_question` that `reference_workbench.py` or the history-compatible `historical_workbench.py` can read. The agent decides whether external lookup, internal world design, narrative payoff, prose downtoning, or deletion is the right next move.

```powershell
python .\novel_assistant\tools\novel_assistant\detail_accountability.py "第一卷/正文/01_石桥镇.md" --handoff-json "novel_assistant/reports/detail_accountability/detail_support_questions.json"
```

## Delivery Discipline

When responding to the author, focus on the creative consequence: what attention the detail asks for, what world mechanism would make it worth keeping, and what prose-level adjustment would make the scene cleaner. Do not list every candidate from a report.

If a generated detail needs confirmation before becoming durable, say that plainly after the useful creative answer. Do not write it into Wiki, glossary, foreshadowing, or information debts unless the author explicitly confirms it as stable project truth.

## Persistence

Detail accountability reports and question packets are temporary. They live under `reports/` and remain outside retrieval truth. Confirmed details still require the normal `canon_sync_after_approval` path, with source status and supporting mechanism recorded in the correct knowledge layer.
