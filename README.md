# 西幻史诗工作区

本仓库只保留四个明确层级：

- `第一卷/`：当前剧情工作区。
- `设定集/`：由 Wiki 自动生成的对人阅读版，不手工修改。
- `novel_assistant/knowledge_base/wiki/`：活动设定正本。
- `归档/`：旧稿、旧设定和参考文本；只供追溯，不参与当前规划与检索。

## 当前入口

- 剧情规划：`第一卷/大纲.md`
- 已确认素材与待定问题：`第一卷/素材池.md`
- 设定阅读：`设定集/README.md`
- 设定维护：`novel_assistant/knowledge_base/wiki/`

第一卷目前没有活动细纲或正文。工作顺序是：对话推演剧情节点 → 确认后写入大纲 → 设计动作层细纲 → 起草正文。未经确认的方案、诊断和样张默认只留在对话中。

## 权威边界

- Wiki 与确认后的结构化知识卡是正本。
- `第一卷/大纲.md` 是唯一活动剧情规划。
- `第一卷/素材池.md` 只提供素材，不自动拥有大纲效力。
- `设定集/` 是可重建阅读视图。
- `归档/` 中的内容全部失去活动版本效力。

重建知识派生层：

```powershell
python .\novel_assistant\tools\novel_assistant\rebuild_all.py
python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-all
```
