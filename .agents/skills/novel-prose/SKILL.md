---
name: novel-prose
description: >-
  Use when drafting, rewriting, expanding, polishing, or reviewing Chinese novel prose
  and chapter drafts in 《西幻史诗》. Routes the agent to the canonical style guide and
  scene-scoped Wiki facts without turning aesthetic preferences into a rigid checklist.
---

# 正文写作与语言修订 (`novel-prose`)

本 Skill 只负责按需挂载文风正本与场景查证边界，不规定固定生成步骤。

## 按需读取

1. 必读文风正本：[文风指南](../../../wiki/meta/style_guide.md)。
2. 涉及章节节奏、开篇详略或人物选择取舍时，补读 [创作偏好](../../../wiki/meta/creative_preferences.md) 对应小节。
3. 仅读取当前场景直接出场的人物、地点、机制与当前卷工作稿；可用轻量检索补全关联事实：
   ```bash
   python3 tools/novel.py search "<场景人物或地点关键词>" --hops 1
   ```
   若需把上下文打包给外部协作，运行 `python3 tools/novel.py pack "<主题>" --mode prose`。

## 交付边界

- **直接交付文本**：正文与扩写保留已认可的叙述节奏与详略，不把局部扩写膨胀成逐帧动作分镜，也不以自我评审报告代替稿件。
- **尊重有限视角与知识边界**：严禁将 `planned` 未来大纲或作者层秘密当成角色此刻已知事实；开篇与关键节点的知情范围以对应 Wiki 为准。
- **临时细节留在稿子里**：普通写稿授权只改对应稿件，不自动把临时发明的物件、称谓或人物写入 `wiki/`。
- **正文成章后**：可用 `python3 tools/novel.py compile --volume 1 --no-write` 核对章节字数与进度。
