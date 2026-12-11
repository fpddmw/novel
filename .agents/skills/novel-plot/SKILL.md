---
name: novel-plot
description: >-
  Use when discussing story plot, character arcs, volume outlines, narrative scene
  outlines (细纲), chapter pacing, or readability and continuity reviews in 《西幻史诗》.
  Routes the agent to creative preferences, active volume files, and lightweight retrieval.
---

# 剧情讨论、大纲细纲与审阅 (`novel-plot`)

本 Skill 用于剧情推演、卷纲/细纲撰写与可读性审阅；核心标尺是[有限认识与具体创作](../../../wiki/meta/creative_preferences.md#根本原则有限认识与具体创作)与**“即便俗套也不能安全”**。

## 按需读取

1. 必读：[创作偏好](../../../wiki/meta/creative_preferences.md)（共同审美见 [作者偏好入口](../../../wiki/meta/author_preferences.md)）。
2. 读取对应卷活动入口：[新版大纲](../../../新版大纲.md)、[第一卷工作区](../../../第一卷/README.md) 或 [第二卷工作区](../../../第二卷/README.md)。
3. 核查人物处境、关系、所知、时间与物质条件时，用 CLI 快速查证：
   ```bash
   python3 tools/novel.py search "<人物/事件/机制关键词>" --hops 1
   ```
   分清 `stable`（硬边界）、`current_draft`（现稿事实）与 `planned`（可被写作现场修正的规划），绝不让旧规划惯性压住更有活力的剧情发展。

## 产物与粒度对照

| 作者需要 | 交付方式 |
|---|---|
| 创作看法与写法判断 | 直接给有锐度的作品理解、审美取舍与改进方案，不空谈原则 |
| 剧情讨论 | 讲清硬因果、人物大胆选择、代价、火花与后续空间；默认留在对话不擅自落盘 |
| 梗概 / 章节概括 | 用与作者讨论的流畅语气讲清完整经过、心理起伏与交锋；说“开始写”后交付的仍是梗概而非成品章 |
| 叙事性细纲 / 完整故事 | 首先是过瘾耐读的连续故事，写出人物脾气、交锋内容与节奏起落，凡火花刚起处给足篇幅不过早收束 |
| 审阅 | 先抓影响阅读冲击力、活气或连续性的根本问题并给具体证据；无修改授权不擅自改稿 |

## 协作提醒

- 直接拿有胆识、带取舍的具体方案，不把所有选择驯化成“最安全最优解”，也不把关键难题原样退回作者。
- 仅在作者明确要求落盘或确认稳定设定后，再按 `novel-sync` 维护文件。
