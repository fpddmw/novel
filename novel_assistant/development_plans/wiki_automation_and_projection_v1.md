# Wiki Automation and Projection V1

## Status

Implemented as the current Wiki-first development track.

The goal was to keep author collaboration free-form and atomic while giving the assistant safe durable-memory infrastructure. That goal is now represented by four implemented layers:

- Wiki source layer;
- persistence inbox;
- Wiki projection exports;
- Wiki maintenance reports.

## Delivered Layers

### 1. Wiki Source Layer

Implemented:

- `novel_assistant/knowledge_base/wiki/` is the human-readable source layer.
- Wiki pages use lightweight frontmatter and prose bodies.
- `build_wiki_index.py` generates:
  - `novel_assistant/retrieval/index/wiki_pages.jsonl`
  - `novel_assistant/retrieval/index/wiki_links.jsonl`
- Wiki pages feed search index, context packs, and story graph.
- `wiki/meta/` holds methodology memory and author preference pages, not story canon.

Boundary:

- Wiki is trusted source material.
- Generated JSONL indexes are rebuildable caches.

### 2. Persistence Inbox

Implemented:

- `persistence_inbox.py add`
- `persistence_inbox.py list`
- `persistence_inbox.py render`
- `persistence_inbox.py mark`
- `persistence_inbox.py promote-memory`
- `persistence_inbox.py promote-wiki-note`

Storage:

- `novel_assistant/reports/persistence_inbox/inbox.jsonl`
- `novel_assistant/reports/persistence_inbox/review.md`

Boundary:

- The inbox is a low-authority review queue.
- It is excluded from retrieval and vector manifests.
- It lets the assistant collect possible durable updates without interrupting creative work.
- Nothing in the inbox becomes canon unless promoted after explicit author approval.

### 3. Wiki Projection

Implemented:

- `wiki_projection.py export-all`
- `wiki_projection.py update-block`

Generated author-facing views:

- `设定相关/generated_character_index.md`
- `设定相关/generated_wiki_world_reference.md`
- `第一卷/generated_volume_01_reference.md`
- `第一卷/generated_open_threads.md`

Boundary:

- Projection files are generated reading views, not source truth.
- They are excluded from retrieval and vector manifests.
- Managed block updates only touch content between `<!-- wiki:begin id -->` and `<!-- wiki:end id -->`.

### 4. Wiki Maintenance

Implemented:

- `wiki_maintenance.py`

Report output:

- `novel_assistant/reports/wiki_maintenance/last_report.md`

Checks:

- broken Wiki links;
- orphan pages;
- alias collisions;
- entities that still lack Wiki pages;
- Wiki pages that lack entity records;
- manuscript-derived candidates needing review;
- status/scope warnings that may cause over-recall.

Boundary:

- Maintenance reports are diagnostics under `reports/`.
- They are not canon and not retrieval truth.

### 5. Derived Retrieval Refinement

Implemented:

- context packs show Wiki hits before relationship assertions and graph hits;
- context packs label methodology pages as non-canon;
- context packs expand through explicit Wiki links in a limited way;
- generated projection files and persistence reports remain excluded from retrieval.

## Remaining Future Work

These are still useful but intentionally deferred:

- richer Wiki migration from legacy JSON cards and old setting documents;
- stronger query-time status/scope gating for late-volume or future-outline material;
- online historical research loop that feeds temporary reports and optional inbox candidates;
- real local embedding backend after Wiki/graph retrieval is stable;
- richer batch-review UI or editor integration for persistence inbox decisions;
- optional automated stale-memory report for `wiki/meta/`.

## Operating Principle

Do not create a fixed author workflow.

The assistant should keep ordinary creative collaboration natural. Tools may collect candidates, generate reports, export Wiki views, or rebuild caches in the background, but the author should not be forced into per-item synchronization or rigid review steps.

When durable persistence matters:

1. collect candidates quietly into the inbox;
2. batch-render review material;
3. promote only explicitly approved items;
4. rebuild derived layers;
5. keep temporary work out of canon.
