# canon_sync_after_approval

## Purpose

Synchronize confirmed canon into the knowledge base after explicit author approval or an unambiguous author correction to stable project truth.

This skill protects the project from accidental canonization of temporary ideas, research suggestions, sample prose, diagnostic notes, and unchosen directions.

## Approval Boundary

Use this capability when the author clearly says a detail is settled, should be written into setting, should be synced into the knowledge base, should be treated as the official version, or gives an equivalent direct confirmation.

Also use it when the author directly corrects the assistant's understanding of a stable setting, character baseline, relationship, world rule, faction definition, term, or durable writing boundary and the intended replacement is concrete enough to write. In that case, the agent should not require the author to manually maintain the file.

Do not infer approval from enthusiasm, preference, praise, "先这样看看", or the fact that an option was useful in conversation. The agent's recommendation is not authorization.

If a statement could be a trial direction rather than canon, ask one minimal confirmation question and stop there. Do not create a pending file unless the author explicitly asks to park the uncertainty.

## Judgement Habit

Before editing, decide what kind of canon the confirmed detail is. It may belong to hard setting, character baseline, relationship baseline, faction definition, terminology, current-draft continuity, knowledge boundary, information boundary, plot planning, voice note, style principle, or source traceability.

If the confirmed detail began as generated texture, do not sync only its surface wording. First decide what makes it real: a world mechanism, social practice, material object, historical analogue, private relationship history, information debt, or later payoff. A conspicuous symbol or custom should not enter terminology, foreshadowing, or Wiki as a naked label; it needs the surrounding support that justifies its visibility.

Read `novel_assistant/knowledge_base/canon_layers.json` and, when useful, inspect the derived relation assertions to see which existing record will be changed. The relation layer is not edited directly; it tells the agent where the source truth likely lives.

Use the smallest correct layer. Avoid copying the same fact across many files unless separate layers truly need separate reminders. Check whether the detail already exists, whether it contradicts a current card, and whether an update would accidentally make a temporary scene sample look like established history.

If the confirmation changes several dependencies, use impact analysis or direct source reading before editing. The goal is not to make the knowledge base exhaustive; it is to keep future retrieval trustworthy.

## Editing Discipline

Update only canonical Markdown, YAML, or JSON files that need the confirmed change. Update `entities.json` only when a new stable entity, alias, or searchable term is needed. Update `sources.json` only when source traceability or file-level canon status changes.

After canonical files change, run:

```powershell
python .\novel_assistant\tools\novel_assistant\rebuild_all.py
```

This refreshes relation assertions, JSON retrieval, and the vector manifest. Do not edit files under `novel_assistant/retrieval/index/` by hand.

Report what changed, where it changed, and what remains unsynced. If a detail stayed out because it was still temporary or belonged in conversation only, say so.

## Sync Helper

`canon_sync.py` can reduce manual JSON maintenance without replacing judgement.

Use `route` when the target layer is not obvious:

```powershell
python .\novel_assistant\tools\novel_assistant\canon_sync.py route "作者确认或纠正文本" --confirmed
```

Use `apply` only after deciding the smallest correct source file and field:

```powershell
python .\novel_assistant\tools\novel_assistant\canon_sync.py apply --path "novel_assistant/knowledge_base/characters/<character_id>.json" --field "scene_rules" --mode append --value "确认后的稳定边界" --confirmed --reason "作者明确确认人物基准"
```

The helper refuses to write without `--confirmed`, edits only JSON files inside `knowledge_base/`, rebuilds derived layers by default, and prints a sync report. If the change touches Markdown source files or requires creative rewriting of a card, edit directly with the same discipline and then rebuild.

Do not feed exploratory discussion, generated sample details, or reference workbench ideas into `apply`. If the author has not clearly confirmed the detail, ask one minimal confirmation and stop.

## Persistence

This is the only current skill that may update `knowledge_base/`. It must not sync brainstorming, validation examples, historical mechanisms, prose samples, sample-only names or objects, generated dialogue, or review findings without explicit approval.
