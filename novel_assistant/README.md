# novel_assistant

`novel_assistant/` 是《西幻史诗》的本地写作辅助层。当前采用单一写作协调者，旧 skill 中心模式与逐人物角色扮演流程已退役。

## 入口

[写作协调说明](agent/orchestration.md)明确产物与协作方式，[作者偏好入口](knowledge_base/wiki/meta/author_preferences.md)提供共同审美及按需读取指引。[语言政策](LANGUAGE_POLICY.md)适用于全部工作。

按当前任务选择[创作偏好](knowledge_base/wiki/meta/creative_preferences.md)、[设定设计偏好](knowledge_base/wiki/meta/worldbuilding_preferences.md)或[文风指南](knowledge_base/style_samples/style_guide.md)，再读取相关 Wiki、卷别工作稿和正文。无需每次全量读取。持久化维护查[记忆与同步规则](knowledge_base/wiki/meta/agent_memory_policy.md)。

## 目录

- `agent/`：当前运行说明。
- `knowledge_base/`：Wiki、兼容卡片、时间线、知识边界与参考。
- `retrieval/`：可重建关系、搜索、图谱与向量缓存。
- `context_packs/`：针对具体问题生成的临时上下文包。
- `tools/novel_assistant/`：检索、查证、同步、重建与验证工具。
- `reports/`：临时报告，不是正典。
- `evaluation/`、`development_plans/`：非运行时用例及历史开发记录。
- `creative_agents/`、`skills/`、`workflows/`：退役说明，不是运行入口。

工具提供材料，协调者完成创作判断。各类来源的地位见[知识库说明](knowledge_base/README.md)。作者授权的同步完成后运行（macOS / Linux 用 `python3`，Windows 用 `python`）：

```bash
python3 novel_assistant/tools/novel_assistant/rebuild_all.py
```

自检：`python3 novel_assistant/tools/novel_assistant/validate_all.py`。
