# 小说助手项目说明

> 2026-10-06状态：第一卷既有前半卷事件与新确认的后半卷追查、婚礼前破局及婚礼入侵，按 planned 在第一卷/大纲.md 维护；从第一卷/README.md进入下一轮全卷重排。旧细纲、行动线和旧章节卡片仍退出活动剧情检索。


`novel_assistant/` 服务《西幻史诗》的长期创作、知识维护和资料支撑。当前由单一写作协调者完成判断，退役角色扮演与 skill 工作流不再作为方法。

## 阅读与工作

运行从[协调说明](agent/orchestration.md)和[作者偏好入口](knowledge_base/wiki/meta/author_preferences.md)进入，语言遵守[语言政策](LANGUAGE_POLICY.md)。

剧情、章节与可读性问题查[创作偏好](knowledge_base/wiki/meta/creative_preferences.md)。设计人物与世界、撰写设定条目或修订中文表达时，查[写作要求与注意事项](knowledge_base/wiki/meta/writing_guidelines.md)。具体事实查对应 Wiki 和当前卷文件。[作者偏好入口](knowledge_base/wiki/meta/author_preferences.md)提供按任务选择的阅读指引。

协调者核对人物所知、关系、时间、空间、身体、制度和物质条件，匹配作者要的产物与规模。直接交付故事、细纲、正文或有证据的审阅，不向作者展示内部打分和固定通过门。

## 来源与状态

稳定人物、机制与关系以 Wiki 为维护正本；兼容卡片保留必要结构化信息。当前稿连续性可随修订变化，大纲和细纲是有状态的创作材料，历史研究、样张与讨论默认不成为正典。

[知识库说明](knowledge_base/README.md)解释来源分层；[记忆与同步规则](knowledge_base/wiki/meta/agent_memory_policy.md)统一授权和更新方式。明确授权的同步由协调者完成全部必要来源与引用更新，不重复索取同一许可。

## 工具与隔离

目录用途见[本地写作辅助层](README.md)。常用工具包括检索上下文、声口查阅、资料工作台、影响分析、正典同步及索引重建；工具提供证据和派生材料，不决定创作答案。

运行提示、退役流程、报告、评估、开发记录和生成上下文包不进入检索真相层。`归档/` 保留追溯材料，`设定集/` 是 Wiki 的派生阅读视图。

同步后运行 `tools/novel_assistant/rebuild_all.py`；需要更新阅读视图时再运行 `wiki_projection.py export-all`。索引与阅读视图不作为独立正本。
