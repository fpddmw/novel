---
name: novel-worldbuild
description: >-
  Use when designing or revising characters, factions, institutions, locations, world
  history, social order, magic or object mechanisms, or authoring new Wiki pages in
  《西幻史诗》. Routes the agent to worldbuilding preferences and Wiki page conventions.
---

# 设定设计与 Wiki 撰写 (`novel-worldbuild`)

本 Skill 用于人物、世界机制、势力制度、历史与物件的设计及 Wiki 编写：好设定既要硬朗经得起推敲，更要像干柴一样能往故事里点火。

## 按需读取

1. 必读：[设定设计偏好](../../../wiki/meta/worldbuilding_preferences.md)。
2. 撰写或重构 Wiki 页面结构、判断人物归档深度时，按需阅读 [Wiki 页面写法与归档分级](references/wiki_authoring.md)。
3. 设计前先查现有正本，避免重复建页或制造别名冲突：
   ```bash
   python3 tools/novel.py search "<概念/势力/人物名>" --hops 1
   ```

## 设计与入库边界

- **先落活人、欲望与后果**：机制和制度必须写透它怎么转、谁抓在手里、凭什么让人敬畏或眼红、付出什么具体代价，让对手与对立路线同样强大迷人。
- **写活人，不写闭合心理公式**：按“写错后伤害有多大”分三档决定人物档案深度，给角色留出在写作现场爆发出惊喜的余地。
- **史料是想象力的跳板**：外部历史/工艺/医学查证可中英双语检索，但只作灵感与质感参照，经作者确认后才入正本。
- **授权入库后**：按 `novel-sync` 跑 `python3 tools/novel.py export && python3 tools/novel.py check --export` 验收。
