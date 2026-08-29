# novel_assistant

`novel_assistant/` 是《西幻史诗》的本地写作辅助层。

当前运行时采用单一写作协调者。旧 skill 中心模式和逐人物角色扮演多代理模式均已退役。普通创作入口是：

- `LANGUAGE_POLICY.md`
- `agent/orchestration.md`
- `knowledge_base/wiki/meta/author_preferences.md`
- `knowledge_base/style_samples/style_guide.md`（正文任务）

## 目录

- `agent/`：当前写作运行说明。
- `knowledge_base/`：Wiki、人物卡、势力卡、时间线、知识边界和其它可信来源。
- `retrieval/`：可重建的关系、搜索、图谱和向量缓存。
- `context_packs/`：针对具体问题生成的临时上下文包。
- `tools/novel_assistant/`：检索、查证、同步、重建和验证工具。
- `reports/`：临时报告，不是正典。
- `evaluation/`：非运行时回归用例。
- `development_plans/`：历史开发记录。
- `creative_agents/`、`skills/`、`workflows/`：退役说明，不是运行入口。

## 基本边界

创作先匹配产物类型和规模。人物行动、视角、知识边界、情绪、世界机制与现实条件由同一写作协调者综合判断。工具提供材料，不决定答案。

临时脑暴、样张、诊断、查证和上下文包不进入知识库。确认正典修改后运行：

```powershell
python .\novel_assistant\tools\novel_assistant\rebuild_all.py
```
