# 设定更新同步工作流

## 适用问题

用于把新正文、作者明确确认的设定修正、人物理解修正或审查后确认的改动同步到知识库，防止正文、设定、时间线、关系层和检索层脱节。

## 输入

- 新增或修改的正文/设定片段。
- 影响范围：人物、势力、术语、伏笔、章节规划、时间线、文风。
- 是否已确定为正本；如果不明确，只做最小确认，不写入知识库。

## 检索内容

- `novel_assistant/knowledge_base/entities.json`
- `novel_assistant/knowledge_base/sources.json`
- `novel_assistant/knowledge_base/canon_layers.json`
- `novel_assistant/retrieval/index/canon_assertions.json`
- 对应人物卡、势力卡、术语表、伏笔表、时间线和章节规划。
- 受影响的原始正文/大纲/设定文档。

## 判断规则

1. 先判断这是稳定设定、人物基准、势力定义、术语、当前稿连续性、剧情规划、参考材料、临时构想还是待确认信息。
2. 同步到最小必要位置，不重复写十处；不要手动编辑派生关系层。
3. 如果是新专名，加入 `entities.json`。
4. 如果是新章节事件，更新 `novel_assistant/knowledge_base/timelines/volume_01.json` 与 `novel_assistant/knowledge_base/chapter_plans/volume_01.json`。
5. 如果是新伏笔，必须写清 introduced、meaning_known_to_reader、meaning_known_to_characters、payoff、risk。
6. 如果是人物性格、声口或关系修正，优先更新对应人物卡或 `voice_library/characters.json`，并保持样句只是例子。
7. 剧情探索、样张细节、一次性历史机制和审稿判断默认不入库。
8. 同步后运行 `python .\novel_assistant\tools\novel_assistant\rebuild_all.py`。

## 输出格式

```markdown
## 变更摘要

## 需要更新的文件

## 更新内容

## 待确认问题

## 索引重建
```

