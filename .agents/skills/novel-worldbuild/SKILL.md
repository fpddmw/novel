---
name: novel-worldbuild
description: >-
  Use when designing or revising characters, factions, institutions, locations, world
  history, social order, magic or object mechanisms, or authoring new Wiki pages in
  《西幻史诗》. Routes the agent to worldbuilding preferences and Wiki page conventions.
---

# 设定设计与 Wiki 撰写 (`novel-worldbuild`)

本 Skill 用于人物、世界机制、势力制度、历史与物件的设计及 Wiki 编写。

## 按需读取

1. 必读：[设定设计偏好](../../../wiki/meta/worldbuilding_preferences.md)。
2. 撰写或重构 Wiki 页面结构、判断人物是否值得建页时，按需阅读 [Wiki 页面写法与归档分级](references/wiki_authoring.md)。
3. 设计前先查现有正本，避免重复建页或制造别名冲突：
   ```bash
   python3 tools/novel.py search "<概念/势力/人物名>" --hops 1
   ```

## 设计与入库边界

- **先落人、行当与后果**：机制和制度必须回答“它怎么转、谁碰得到、花什么代价、平时怎样限制人的行动”，不只写名词解释。
- **人物归档克制**：按“写错后伤害有多大”分三档决定档案深度，不为一次性路人建完整人物页，也不把活人写成闭合的心理机器。
- **史料与外部参考**：外部历史/工艺/医学查证可中英双语检索，但只作想象资源与压力测试，不未经作者确认直接升格为世界正典。
- **写完入库后**：如已获作者同步授权，按 `novel-sync` 跑 `python3 tools/novel.py export && python3 tools/novel.py check --export` 验收。
