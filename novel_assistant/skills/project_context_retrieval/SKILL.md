# project_context_retrieval

## Purpose

Find the project material that can change a creative judgement.

This skill is not a file collection routine. Its value is discrimination: it helps the agent decide which manuscript, outline, canon, timeline, voice, style, foreshadowing, or knowledge-boundary material matters for the current page problem, and which material would only add noise.

## Judgement Habit

Start from the local writing question. Ask what the scene, plan, dialogue, or sample appears to be trying to do, then look for context that could support or challenge that function.

Useful context often includes constraints, but the most valuable retrieval also finds counterpressure: a later outline beat that the current page has not earned, a character knowledge boundary that blocks an easy line, a timeline position that changes what is possible, a voice note that makes a proposed exchange too direct, or a style sample that shows a different density than the draft is using.

Do not let existing material silence the page. The outline may explain why a beat exists, but the agent may still question whether this is the right local route. Retrieval should make that judgement better grounded, not more obedient.

When a noun is carrying social or structural weight, treat it as a relation node rather than a loose keyword. A relation node may point to prior appearances, aliases, household or office ties, professional roles, institutional position, successors, subordinates, witnesses, later consequences, or a repeated public mechanism. The retrieval habit is to follow those live edges far enough to see whether the current answer is inventing over an existing structure. This is not a case template; it is how the agent keeps local invention connected to the rest of the manuscript.

## Material Sense

Prefer stable project sources first: relation assertions for precise canon boundaries, then manuscript, setting files, knowledge cards, timelines, knowledge boundaries, information debts, foreshadowing, voice library, style samples, source records, and outline material. Use the retrieval index or context pack tools when they save time; read files directly when texture, exact wording, or nearby scene behavior matters.

Relation assertions may include linked entities and relationship targets. Use those links to follow a person, faction, office, location, term, object, or knowledge node across files when it can change the judgement. Treat the link as a pointer to source evidence, not as a new hand-written canon fact.

Vector recall is available as a supplement through `context_pack.py --use-vector` or `vector_search.py`. Use it only after precise relation/entity/tag/keyword recall, and only to catch nearby phrasing that hard filters may miss.

Treat retrieval status as part of the evidence. `stable` and `current_draft` can constrain contradiction risk. `outline_draft` and `planned` can explain intended direction but should not freeze creative alternatives. `reference` can enrich mechanism or style. Temporary reports and generated context packs are not source truth.

When using `context_pack.py` or `creative_brief.py`, read the material tiers before reading individual excerpts. Strong boundaries and current-page material shape what is possible now; information debts and foreshadowing show variable space; planning material is a future-facing aid, not a verdict. If a planned beat conflicts with local page function, character knowledge, or the draft's current emotional logic, the retrieval result is evidence for discussion rather than a command to obey the plan.

Gather less than seems possible. A compact answer usually needs the few facts, passages, and open debts that actually change the response. If a source does not alter pressure, knowledge, causality, voice, style, or canon boundary, leave it out.

## Delivery Discipline

The visible answer does not need a context dossier. Summarize only the boundaries that matter to the author’s decision: what is established, what is uncertain, what the page must preserve, what it is free to invent, and what should be treated as temporary.

When handing material to another skill, pass the reason the material matters and its status, not just the file name. For example, a timeline note matters because it changes what a character can know; a style sample matters because it shows how much historical texture the prose can absorb before becoming display; a planned chapter beat matters as intention, not as a fixed event.

## Persistence

Retrieved context, notes, and working assumptions remain temporary. Do not save them into `knowledge_base/`, and do not add them to retrieval. A retrieved fact becomes canon only if it already exists in canon or the author later confirms it through `canon_sync_after_approval`.
