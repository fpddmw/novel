# 西幻史诗工作区

本仓库分为四个主要层级：

- `第一卷/`：当前剧情规划与细纲工作区。
- `设定集/`：由 Wiki 生成的作者阅读版，不手工维护。
- `novel_assistant/knowledge_base/wiki/`：人物、世界、势力、地点和方法记忆的活动正本。
- `归档/`：旧稿、旧设定和外部参考，只供追溯，不参与当前规划与检索。

## 当前入口

- 卷级剧情：`第一卷/大纲.md`
- 已确认素材与待定问题：`第一卷/素材池.md`
- 章节细纲工作区：`第一卷/细纲/`
- 第一卷各工作文件状态：`第一卷/README.md`
- 设定阅读：`设定集/README.md`
- 设定维护：`novel_assistant/knowledge_base/wiki/`

第一卷目前没有活动细纲与正文；细纲将由作者在现有卷纲与参考方案上自行确定。未经确认的方案、诊断和样张默认只留在对话中；作者明确要求同步后，才写入相应规划或正典文件。

## 权威边界

- Wiki 与确认后的结构化知识卡是长期正本。
- `第一卷/大纲.md` 保存已确认的卷级剧情节点。
- `第一卷/细纲/` 内经作者确认后建立的文件是章节执行工作稿，其状态以 `第一卷/README.md` 为准。
- `第一卷/素材池.md` 提供素材，不自动拥有大纲效力。
- `设定集/` 是可重建阅读视图。
- `归档/` 内容全部失去活动版本效力。

重建知识派生层：

```powershell
python .\novel_assistant\tools\novel_assistant\rebuild_all.py
python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-all
```
