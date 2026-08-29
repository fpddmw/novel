# Context Pack Support

`context_packs/` is backend support for the writing assistant agent. A context pack temporarily gathers material needed for a writing question; an export pack packages that material for plot discussion, action-outline planning, or outside AI drafting. Neither form is manuscript or canon.

## Role

The agent may use context packs when it needs a compact view of relevant manuscript, outline, character, timeline, foreshadowing, knowledge-boundary, voice, and style material. Export packs are for cases where the author wants a portable packet to continue discussion or drafting elsewhere. The author can simply ask a natural creative question.

## Maintenance Command

From the repository root:

```powershell
python .\novel_assistant\tools\novel_assistant\context_pack.py "问题文本" --mode scene
python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-pack "问题文本" --type scene
python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-pack "剧情/大纲问题" --type plot
python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-pack "外部 AI 写作任务" --type external_ai
```

Modes are internal organization hints:

- `scene`
- `dialogue`
- `brainstorm`
- `continuity`
- `style`
- `sync`

Export pack types:

- `scene`: action-outline packet for a local scene unit.
- `plot`: plot/discussion packet for direction and outline refinement.
- `external_ai`: stricter drafting packet for another AI, with canon and reveal boundaries.

## Persistence Boundary

- Generated context packs and export packs are disposable support.
- They are excluded from retrieval indexing.
- They must not be treated as confirmed setting.
- If a response introduces new canon, wait for explicit author approval and then use `canon_sync.py` or perform the smallest confirmed source edit before rebuilding derived layers.
