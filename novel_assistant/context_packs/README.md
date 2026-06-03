# Context Pack Support

`context_packs/` is backend support for the writing assistant agent. A context pack temporarily gathers material needed for a writing question; it is not manuscript, not canon, and not a required user-facing workflow.

## Role

The agent may use context packs when it needs a compact view of relevant manuscript, outline, character, timeline, foreshadowing, knowledge-boundary, voice, and style material. The author can simply ask a natural creative question.

## Maintenance Command

From the repository root:

```powershell
python .\novel_assistant\tools\novel_assistant\context_pack.py "问题文本" --mode scene
```

Modes are internal organization hints:

- `scene`
- `dialogue`
- `brainstorm`
- `continuity`
- `style`
- `sync`

## Persistence Boundary

- Generated context packs are disposable support.
- They are excluded from retrieval indexing.
- They must not be treated as confirmed setting.
- If a response introduces new canon, wait for explicit author approval and then use `canon_sync_after_approval`.
