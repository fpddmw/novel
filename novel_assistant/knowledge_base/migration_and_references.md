# 迁移、复制、索引与引用说明

## 已处理方式

- 未移动任何现有正文、大纲、设定或楔子素材。
- 未改名 `第一卷/正文/01_石桥镇.md`，它继续作为第一章正文工作稿。
- 新建 `novel_assistant/knowledge_base/` 下的卡片是提炼层，不替代原文。
- `novel_assistant/retrieval/index/` 下的关系断言、搜索索引和向量清单都是脚本生成的派生层，可删除后重建。

## 原始材料保留位置

- 正文：`第一卷/正文/`
- 第一卷大纲：`第一卷/大纲.md`
- 后续章节规划：`第一卷/后续章节规划.md`
- 编辑审校口径：`第一卷/编辑审校总表.md`
- 世界设定：`设定相关/`
- 楔子素材：`楔子/`
- 文风与写作纪律：`创作指令.md`

## 新建引用关系

- `novel_assistant/knowledge_base/sources.json` 记录原始材料与知识卡的对应关系。
- `novel_assistant/knowledge_base/canon_layers.json` 记录正典层级、状态和同步边界。
- `novel_assistant/knowledge_base/entities.json` 记录检索时使用的人名、别名、势力、地点和术语。
- 人物卡、势力卡、伏笔卡、时间线卡均通过 `source_refs` 指回原始材料。

## 当前复制策略

本次没有复制大段正文。知识库只摘录结构性事实和写作规则，正文仍以原文件为准。

需要生成上下文时，由 `novel_assistant/tools/novel_assistant/context_pack.py` 先读取关系断言，再从索引中提取片段；这些片段进入 `novel_assistant/context_packs/generated/last_context_pack.md`，属于临时工作产物。

## 后续维护

1. 正文改动后，先确认是否产生新事实。
2. 如果只是语言润色，通常不用改知识库。
3. 如果新增或修正人物、势力、术语、伏笔、事件结果、规则或关系边界，更新最小对应 JSON。
4. 更新后运行 `python .\novel_assistant\tools\novel_assistant\rebuild_all.py`。
5. 生成新的上下文包前，以最新关系断言和索引为准。

