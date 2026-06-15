# temporary_workspace_hygiene

## Purpose

Keep temporary working documents under `novel_assistant/reports/` from becoming accidental semi-canon, stale design dumps, or retrieval-confusing archives.

This skill is for cleanup after brainstorming, mechanism design, reference synthesis, review work, or canon synchronization. It preserves the useful audit trail only when it has a current purpose, and removes or compresses material that has been confirmed, rejected, superseded, or left without a next action.

## Judgement Habit

First identify the document's current function. A temporary file may be an active workbench, a source ledger, a synthesis report, a review report, a cleanup status note, or an obsolete scratchpad. If it has no active question, no needed ledger, and no next action, it should not remain as a bulky open work document.

Separate synced content from active work. When stable material has been moved into Wiki, JSON, YAML, or source setting files, the temporary document should not preserve full duplicated canon. It may keep a short status note pointing to the authoritative files and naming what was synced.

Delete or compress rejected material. Demonstration scenes, sample prose, candidate names, mechanisms, examples, or directions that the author has explicitly rejected should not remain in a prominent temporary workbench. If there is a reason to remember the rejection, keep only a short note describing the boundary, not the full failed text.

Open questions must be real. A temporary document may keep unresolved issues only when each one has a clear next action, owner, or decision point. Vague "continue discussion later" lists become noise. If no next step exists and the author says they do not want open temporary work, clear the list.

Do not clean by canonizing. The answer to a messy workbench is not to move all of it into `knowledge_base/`. Only explicitly confirmed stable material should be synced through `canon_sync_after_approval`; everything else should remain temporary, be summarized, or be removed.

Respect generated report boundaries. Some tool outputs under `reports/` are disposable but useful as recent diagnostics. Do not delete unrelated reports unless the author asked for broad cleanup. Prefer targeted cleanup of the named workbench or clearly obsolete files.

## Cleanup Shapes

Choose the smallest honest shape:

- Active workbench: keep current question, useful evidence, and next decision; remove stale branches.
- Synced status note: replace long duplicated material with links to authoritative files and a short list of synced topics.
- Rejected-material note: keep only the boundary learned from rejection, not the failed sample or full proposal.
- Empty/closed note: state that there is no active temporary work.
- Deletion: use only when the user asks to remove the file or when a generated scratch file has no value and no reference need.

## Relationship To Other Skills

Use after `canon_sync_after_approval` when a temporary design file has fed stable knowledge into the Wiki or setting files.

Use after `reference_workbench` or `historical_workbench` when a source ledger or synthesis is no longer needed, or when the author wants no open temporary work.

Use after `prose_sample_generation` or `creative_direction_brief` when samples or directions have been explicitly rejected and should not remain as project memory.

## Delivery Discipline

Tell the author what was kept, what was removed or compressed, and where the authoritative material now lives. Do not make the cleanup report longer than the cleaned document's current purpose.

When cleaning a file, do not overwrite unrelated user changes. Inspect the file, identify the relevant section, and edit only the intended temporary material.

## Persistence

Temporary workspace hygiene changes files under `reports/` only when the user asks for cleanup or when cleanup is part of a confirmed sync. It must not move material into canon by itself, and it must not add reports to retrieval truth.
