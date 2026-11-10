# 西幻史诗工作区

本仓库分为四个主要层级：

- `第一卷/`：第一卷剧情规划与细纲工作区。
- `第二卷/`：维利亚学院篇的卷级规划工作区。
- `设定集/`：由 Wiki 生成的作者阅读版，不手工维护。
- `novel_assistant/knowledge_base/wiki/`：人物、世界、势力、地点和方法记忆的活动正本。
- `归档/`：旧稿、旧设定和外部参考，只供追溯，不参与当前规划与检索。

## 当前入口

- 卷级剧情：[第一卷大纲](第一卷/大纲.md)、[第二卷大纲](第二卷/大纲.md)
- 第一卷人物：[人物设定、动机和行为档案](第一卷/人物设定、动机和行为档案.md)
- 章节细纲：旧稿全部归档，新章节尚未划分。
- 第一卷入口说明：`第一卷/README.md`
- 第二卷工作区状态：`第二卷/README.md`
- 设定阅读：`设定集/README.md`
- 设定维护：`novel_assistant/knowledge_base/wiki/`
- 偏好与文风：[作者偏好入口](novel_assistant/knowledge_base/wiki/meta/author_preferences.md)，按任务区分创作、设定设计和文字表达。
- 持久化维护：[记忆与同步规则](novel_assistant/knowledge_base/wiki/meta/agent_memory_policy.md)

第一卷于2026-09-18重构为十字堡监狱开场。旧大纲、细纲、正文与素材原件完整移入[归档](归档/第一卷旧稿/20260918_开篇重构/README.md)，当前情节见[第一卷大纲](第一卷/大纲.md)，人物处境与行动依据见[人物档案](第一卷/人物设定、动机和行为档案.md)。归档原件用于追溯；活动材料与检索入口分别维护。当前状态见[第一卷工作区](第一卷/README.md)。

## 权威边界

- Wiki 与确认后的结构化知识卡是长期正本。
- `第一卷/大纲.md` 与 `第二卷/大纲.md` 分别保存对应卷已确认或明确标注状态的卷级剧情节点。
- `第一卷/细纲/` 内经作者确认后建立的文件是章节执行工作稿，其状态以 `第一卷/README.md` 为准。
- 第一卷以 `大纲.md` 维护情节与走向，以 `人物设定、动机和行为档案.md` 维护卷内人物资料与行动依据。
- `设定集/` 是可重建阅读视图。
- `归档/` 内容全部失去活动版本效力。

重建知识派生层：

```powershell
python .\novel_assistant\tools\novel_assistant\rebuild_all.py
python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-all
```
