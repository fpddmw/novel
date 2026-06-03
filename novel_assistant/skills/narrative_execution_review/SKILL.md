# narrative_execution_review

Compatibility note: `style_lint_review` is an obsolete alias. The capability is not a judgement of whether the author's style is "good"; it is a judgement of whether prose performs its intended narrative function.

## Purpose

Review prose for execution: whether the passage actually does the work it appears meant to do.

This skill is especially important for AI-generated samples, because generated prose often becomes smooth, balanced, explanatory, decorative, and low-friction even when the story needs pressure, misreading, cost, or consequence.

## Judgement Habit

Infer the passage's intended function before judging the sentences. Ask what should be different after the passage: what the reader knows, what a character fears, what choice narrows, what relationship shifts, what atmosphere thickens, what clue is planted, or what later action becomes possible.

Then identify the main story process that is supposed to carry that function. A chapter section should not feel like separate displays of worldbuilding, banter, craft, mood, and foreshadowing. The review should ask whether those materials answer the same narrative question and pressure the same situation, or whether they are being stacked to compensate for a weak route through the scene.

Review whether the passage has the right narrative weight. A passage can fail by over-dramatizing minor actions, over-specifying procedure, or delaying simple background that the reader needs immediately. Conversely, it can fail by summarizing a choice or pressure point that should have been acted out. The issue is not exposition versus dramatization in the abstract; it is whether the chosen mode gives the reader the right understanding at the right time.

Then identify only the execution choices that weaken that function. The issue may be static description, camera-like movement, paragraphs that do not turn, explanation replacing event, conflict softened into consensus, historical texture becoming lecture, fake detail, emotional labeling, essay rhythm, over-neat closure, or density that does not match the chapter's job. These are lenses, not boxes to tick.

When reviewing detail density, prefer depth over count. A small number of precise, accountable, naturally placed details can carry more texture than many clever-looking details. Flag details that advertise authorial cleverness, technical specificity, or relationship wit without changing action, causality, reader judgement, or future pressure.

Pay special attention to unearned significance in AI-generated prose. A striking mark, named custom, unusual object, ritual phrase, or historical-looking practice can make the reader expect payoff. If the passage gives such a detail weight, review whether it is actually embedded in world practice, character knowledge, material culture, or later consequence. If not, the revision should either make it real or remove it.

The agent should distinguish a prose execution problem from a plot preference, a continuity problem, or a line-editing problem. If the real issue is knowledge, motive, timing, or causality, say that and use continuity logic. If the issue is what a character would dare to say, use voice judgement.

## Material Sense

Use `创作指令.md`, style samples, nearby manuscript, retrieved chapter context, and optional `style_lint.py` output. Treat lint output as surface evidence only. A flagged phrase matters when it weakens the passage's function, not because the scanner found it.

## Delivery Discipline

Lead with the few findings that most affect the passage. Explain why each one damages the intended effect, then give a concrete revision direction. Do not rewrite by default unless the author asks; when a brief rewrite is useful, keep it targeted.

Also name what already works if it affects revision choices. This prevents the author from discarding useful pressure, image, or rhythm while fixing the weaker part.

## Persistence

Execution review is temporary review material. Reports may exist as disposable tool output, but they are not canon and must not enter retrieval as project truth.
