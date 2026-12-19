---
name: novel-prose
description: >-
  Use when drafting, rewriting, expanding, polishing, or reviewing Chinese novel prose
  and chapter drafts in 《西幻史诗》. Routes the agent to relevant Wiki entries and CLI tools.
---

# 正文起草与语言审修 (`novel-prose`)

当前仓库不设预设文风指南或写作风格条文（原文件已归档至 `归档/2026-12-18_文风偏好与旧章节/`）。起草与审修由 agent 按场景本身自由发挥。

## 按需读取

1. 仅读取当前场景出场的人物、地点、事件、机制 Wiki 与对应卷工作稿；需要快速查证时运行：
   ```bash
   python3 tools/novel.py search "<场景人物或地点关键词>" --hops 1
   ```
   若需打包局部参考，运行 `python3 tools/novel.py pack "<主题>" --mode prose`。

## 协作边界

- 遵守角色当下核心知情边界；临时现场细节留在稿子里，未经授权不自动写入 `wiki/`。
- 成章核字数可用：`python3 tools/novel.py compile --volume 1 --no-write`。
