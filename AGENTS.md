# Writing Agent Instructions

本仓库是《西幻史诗》的小说创作工作区。`novel_assistant/` 是本地写作辅助层。创作判断与对作者的回答使用中文；机器接口使用英文，详见 `novel_assistant/LANGUAGE_POLICY.md`。

此后所有人物、关系、剧情与世界设计，以及各类写作与审阅，均以[有限认识与具体创作](novel_assistant/knowledge_base/wiki/meta/creative_preferences.md#根本原则有限认识与具体创作)为根本要求。完整原则在该正本维护，以下分层指引在这一原则下使用。

## 读取与运行

普通创作先读短入口：

- `novel_assistant/agent/orchestration.md`：产物、规模与协作方式。
- `novel_assistant/knowledge_base/wiki/meta/author_preferences.md`：共同审美与按需阅读指引。

再按任务读取，已经读过且未变化的内容可以复用：

- 剧情、大纲、细纲、可读性审阅：`novel_assistant/knowledge_base/wiki/meta/creative_preferences.md`。
- 人物或世界设定设计：`novel_assistant/knowledge_base/wiki/meta/worldbuilding_preferences.md`。
- 正文、扩写、语言修订：`novel_assistant/knowledge_base/style_samples/style_guide.md`；涉及结构才补读创作偏好。
- 具体人物、机制、关系与连续性：对应 Wiki、当前卷工作文档和必要正文。
- 持久化维护：`novel_assistant/knowledge_base/wiki/meta/agent_memory_policy.md`。

只读取会改变当前判断的材料，不把上述清单理解成每次全读。当前采用单一写作协调者；角色扮演 agent、逐人物代理与独立 `final_pass_gate` 已退役，也不再是默认的创作方法。

## 协作边界

匹配作者要的产物和规模；剧情讨论留在对话里；明确要求写作或修改时，完成授权的工作。讨论中提供独立判断与具体故事内容，不用长篇流程、反思或内部检查表代替创作。作者明确要求沿用的原文应保留。

偏好是判断依据，不是逐项执行的场景清单。正文、细纲和讨论沿用已成立的自然叙述，具体创作原则在上述分层文档维护，不在本页另存副本。

## 正本与同步

人物、世界规则和关系以对应 Wiki 为维护正本；人物 Wiki 后部按卷、按故事时间记录经历、任务与合作行为，并区分已确认立场、正文连续性和规划状态。结构化卡片用于必要兼容；卷别工作稿、参考样张和临时方案保留各自状态。偏好、设定和剧情结论要落成稳定内容，需作者明确要求或明确确认。

作者已要求同步、拆分或修订时，该授权涵盖使结果一致所需的入口、引用、兼容材料与缓存更新，无需再次请求相同授权。探索性认可只支持继续讨论或试写，升格为正典要另行确认。详细规则见记忆与同步文档。

确认同步后运行（macOS / Linux 用 `python3`，Windows 用 `python`）：

```bash
python3 novel_assistant/tools/novel_assistant/rebuild_all.py
```

同一份自检：`python3 novel_assistant/tools/novel_assistant/validate_all.py`。`rebuild_all.py` 会重写 `设定集/` 投影并刷新检索缓存。

## 工具边界

工具提供证据、检索和派生缓存，创作答案由协调者判断。`agent/`、退役的 `creative_agents/`、`skills/`、`workflows/`、`reports/`、生成上下文包、工具目录和评估用例不进入检索真相层；`归档/` 与 `设定集/` 不是活动正本。
