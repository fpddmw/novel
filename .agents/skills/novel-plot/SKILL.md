---
name: novel-plot
description: >-
  Use when discussing story plot, character arcs, volume outlines, narrative scene
  outlines (细纲), chapter pacing, or readability and continuity reviews in 《西幻史诗》.
  Routes the agent to creative preferences, active volume files, and lightweight retrieval.
---

# 剧情讨论、大纲细纲与审阅 (`novel-plot`)

本 Skill 用于剧情推演、卷纲/细纲撰写和可读性审查；以[有限认识与具体创作](../../../wiki/meta/creative_preferences.md#根本原则有限认识与具体创作)为前提。

## 按需读取

1. 必读：[创作偏好](../../../wiki/meta/creative_preferences.md)（共同审美见 [作者偏好入口](../../../wiki/meta/author_preferences.md)）。
2. 按当前卷读取对应活动入口：[新版大纲](../../../新版大纲.md)、[第一卷工作区](../../../第一卷/README.md)（含大纲、全卷时间线、政治承接）或 [第二卷工作区](../../../第二卷/README.md)。
3. 核查人物处境、关系、所知、时间与物质条件时，用 CLI 精准查证：
   ```bash
   python3 tools/novel.py search "<人物/事件/机制关键词>" --hops 1
   ```
   注意区分检索结果中的 `stable`（硬边界）、`current_draft`（现稿事实）与 `planned`（可调整的规划材料），不让旧规划惯性压过现场逻辑。

## 产物与粒度对照

| 作者需要 | 交付方式 |
|---|---|
| 创作看法与写法反思 | 给作品理解、审美取舍与具体判断，不擅自重讲章节经过 |
| 剧情讨论 | 具体原因、人物选择、代价、关系变化与后续空间；默认留在对话，不擅自写文件 |
| 梗概 / 章节概括 | 用与作者讨论的语气讲清完整经过、心理与回应；说“开始写”之后交付的仍是梗概而非成品章 |
| 叙事性细纲 / 完整故事 | 首先是供阅读的连续故事，按阅读顺序让人物经历、感知与思考，不以结构分析代替 |
| 审阅 | 先指出影响阅读或连续性的根本问题并给具体证据；无修改授权不擅自改稿 |

## 协作提醒

- 拿带取舍的具体方案，不把关键难题原样退回作者；欲改核心动机、结局或参与方式时先作提案讨论。
- 仅在作者明确要求落盘或确认稳定设定后，转交 `novel-sync` 维护文件。
