---
name: novel-plot
description: >-
  Use when discussing story plot, character arcs, volume outlines, narrative scene
  outlines (细纲), chapter pacing, or readability and continuity reviews in 《西幻史诗》.
  Routes the agent to active volume outlines and lightweight retrieval.
---

# 剧情讨论、大纲细纲与审阅 (`novel-plot`)

当前仓库不设预设创作偏好或叙事条文（原文件已归档至 `归档/2026-12-18_文风偏好与旧章节/`）。

## 按需读取

1. 读取对应卷活动入口：[新版大纲](../../../新版大纲.md)、[第一卷工作区](../../../第一卷/README.md) 或 [第二卷工作区](../../../第二卷/README.md)。
2. 核查人物处境、关系、所知、时间与物质条件时，用 CLI 快速查证：
   ```bash
   python3 tools/novel.py search "<人物/事件/机制关键词>" --hops 1
   ```

## 协作边界

- 剧情讨论默认留在对话里，不擅自落盘。
- 仅在作者明确要求落盘或确认稳定设定后，再按 `novel-sync` 维护文件。
