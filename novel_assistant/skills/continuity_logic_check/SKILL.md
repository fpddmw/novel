# continuity_logic_check

## Purpose

Judge whether a scene, direction, dialogue, or sample is believable inside the story's chain of knowledge, motive, timing, resources, pressure, and consequence.

This skill is broader than settings consistency. It asks whether the page makes events feel caused rather than arranged.

## Judgement Habit

Start from the proposed material's function. Then ask whether the conditions on the page are strong enough to produce the action, revelation, silence, delay, or choice.

Continuity is not only "does this contradict a card." A passage can obey canon and still feel false if a character knows too much, wants too little, has unexplained access, travels without cost, reacts without pressure, or moves through events while the plot advances around them.

The strongest findings usually involve an invisible missing link: motive not heavy enough for the risk, a clue that reaches the wrong person too early, a social institution that should resist the action, a resource that appears without source, a pressure line that should leave a mark, or an event that does not make the next event more likely or more costly.

Continuity also lives in relation-bearing material. A profession, household, title, office, route, object, institution, or repeated public practice may carry existing ties and future load even when the page names it casually. If retrieved material shows several claims around the same node, do not force an artificial contradiction. Decide whether the manuscript supports coexistence, whether the wording creates ambiguity, whether one relation should be merged or reassigned, or whether the point is still an author-level design choice.

Continuity also includes invented texture that has become too significant to remain texture. If a generated passage gives special visual focus, a name, repetition, secrecy, ritual weight, or chapter-ending placement to a detail, test whether the story has made that detail exist. A detail can be repaired by giving it a social mechanism, material origin, professional use, private history, or later consequence; otherwise the honest repair is removal, not a softer label.

Separate design support from page presentation. A missing logical link may need to exist in a plan, knowledge file, author note, or later reveal so the story remains coherent, but that does not mean the current prose should explain it. On the page, continuity should appear only through what the active viewpoint can observe, infer, misread, fear, exploit, or physically bear. If the mechanism is true but outside the current viewpoint, preserve it as background support and choose a visible trace instead of importing the whole explanation into narration or dialogue.

When repairing a gap, ask what the page needs to make the action believable now. Sometimes the right repair is not an explanation, but a narrower observed effect, a practical cost, a delayed answer, a witness who knows less, a character's wrong but plausible inference, or a material constraint that lets the reader feel the hidden mechanism without being told it.

## Material Sense

Use relation assertions, knowledge boundaries, timelines, timeline positions, information debts, foreshadowing, character and faction cards, manuscript, outline, and relevant historical mechanisms. Treat stable/current-draft records as contradiction evidence, and outline/planned records as intentions that still need local causality.

When a proposed change could ripple, use impact analysis or direct source reading to see what it touches. The tool can identify affected material; the agent must still decide whether the chain is convincing.

`continuity_candidates.py` can produce a temporary candidate report for maintenance audits. Use it when the question is about possible eating-canon risks, source drift, status mismatches, aliases, relation-node overload, or isolation problems. Treat every entry as a candidate for inspection, not as proof of error.

## Delivery Discipline

Report only the issues that would damage reader trust or page force. Distinguish between a hard conflict, a causal gap, a pressure gap, and an emphasis risk when that distinction helps the author, but do not force every answer into labels.

A useful continuity answer preserves the author's intention while repairing the smallest missing condition: a prior hint, a changed witness, a delayed reveal, a more concrete cost, a stronger motive, a narrower action, or a visible consequence.

If the underlying cause needs more design than the scene can responsibly reveal, say where that support belongs and what the prose should show instead. Do not push backstage machinery into the current scene merely because it solved the logic problem during analysis.

If the proposed material works, say so plainly and name any meaningful uncertainty. Do not invent problems to fill space.

## Persistence

Continuity diagnosis is temporary review output. It does not update canon. If the fix requires a stable change, wait for explicit author approval and hand off to `canon_sync_after_approval`.
