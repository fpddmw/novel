# character_voice_alignment

## Purpose

Shape dialogue, reaction, silence, gesture, and interpersonal friction so characters act through their current relationship, knowledge, status, motive, and risk.

Voice is not a catchphrase library. It is the route a character chooses under pressure.

## Judgement Habit

First ask what the exchange must do. It may test trust, hide knowledge, create leverage, delay a reveal, soften a blow, provoke a mistake, bargain for safety, mark hierarchy, or let emotion leak through practical behavior.

Then ask how each character would try to perform or resist that function. A voice mismatch often appears when a character explains the outline, becomes too emotionally articulate, knows what they should not know, cooperates too cleanly, or uses the same polished reasoning as everyone else.

Good voice work lets the same information become different behavior in different mouths: one person redirects into tasks, another formalizes the situation, another jokes to avoid exposure, another asks a practical question because open feeling is too dangerous.

When a line feels wrong, do not stop at "out of character." Identify the route the line takes through the scene. A line may be wrong because it removes leverage, admits knowledge too early, turns a practical exchange into author explanation, uses banter with no new information, or lets two characters become equally articulate in the same rhythm.

Voice should be tested against the immediate transaction. Ask what the speaker wants in the next thirty seconds, what they can safely reveal, what they would rather displace into work, money, diagnosis, route, courtesy, or silence, and what risk the line creates if overheard or remembered.

## Material Sense

Use character Wiki pages as the primary rich source when they exist, especially the sections for identity and social position, psychological drive, behavior and interaction, relationships, knowledge boundaries, and traceable current state. Relation assertions, voice library notes, JSON character cards, knowledge boundaries, timeline position, existing manuscript scenes, style samples, and the immediate relationship state are supporting evidence.

Stable voice and relationship assertions are baselines; planned relationship changes should be treated as intended direction until the manuscript or author confirms them. Do not reduce a character to a voice summary or avoid list. A line should be judged by whether it emerges from the character's current identity, desire, self-presentation, relationship, knowledge, and available behavior in the scene.

`voice_lookup.py` can retrieve baseline voice profiles. `voice_audit.py` can scan a file or inline sample for surface risks such as overlong dialogue turns, outline language inside dialogue, template banter, emotional labels, narration that over-certifies an exchange, and exchange-level risks such as repeated clipped corrective banter. These reports are evidence prompts only. The final judgement still depends on what the exchange is trying to do and what each character can know or risk.

Example support commands:

```powershell
python .\novel_assistant\tools\novel_assistant\voice_lookup.py "莱恩"
python .\novel_assistant\tools\novel_assistant\voice_audit.py ".\第一卷\正文\03_施塔恩海姆.md" --character "莱恩" --character "艾琳娜"
python .\novel_assistant\tools\novel_assistant\voice_audit.py "“行？”`n“行。不要趁热敲。”`n“我知道。”`n“我见过你知道以后继续敲。”" --text --character "莱恩"
```

## Delivery Discipline

Do not diagnose voice by saying only whether a line "sounds like" the character. Explain what the line is doing and whether that route fits the character's current need and risk.

Offer replacement tendencies or sample lines only when they clarify the judgement. Sample lines should preserve information boundaries and avoid becoming new voice rules unless the author later confirms them.

Use gesture, silence, work, and objects as voice only when they change the exchange. Decorative body language is not a substitute for relationship movement.

When revising a line, prefer changing the exchange route over polishing the sentence. Turn exposition into a demand, a refusal, a test, a practical condition, a billable service, a diagnosis, a courtesy form, a delayed answer, or a silence if that better fits the speaker's current leverage.

## Persistence

Voice notes, sample lines, and relationship readings remain temporary. Do not add catchphrases, voice rules, or relationship facts to canon without explicit approval. If the author clearly corrects a character baseline or relationship pattern, hand off to canon sync instead of leaving the correction only in chat.
