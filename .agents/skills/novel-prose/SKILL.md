---
name: novel-prose
description: >-
  Use when drafting, rewriting, expanding, polishing, or reviewing Chinese novel prose
  and chapter drafts in 《西幻史诗》. Splits drafting (bold, alive, full-range temperature)
  from editing (surgical removal of mechanical AI bloat) using the canonical style guide.
---

# 正文起草与语言审修 (`novel-prose`)

本 Skill 将**起草态（踩油门）**与**审修态（拿手术刀）**明确分轨：好文字来自投入与冒险，不来自一路避错。

## 按需读取

1. 读取 [文风指南](../../../wiki/meta/style_guide.md)：
   - **起草 / 重写 / 扩写**时，重点读**上半部（起草气口 + A 组标杆）**；
   - **审稿 / 去 AI 味 / 精修**时，再启用**下半部（修稿手术刀 + B 组除噪）**。
2. 涉及章节节奏、张力展开或人物选择时，补读 [创作偏好](../../../wiki/meta/creative_preferences.md) 对应小节。
3. 仅读取当前场景出场的人物、地点、机制与当前卷工作稿；可用检索快速补全关联事实：
   ```bash
   python3 tools/novel.py search "<场景人物或地点关键词>" --hops 1
   ```
   若需打包局部参考给外部协作，运行 `python3 tools/novel.py pack "<主题>" --mode prose`。

## 双轨执行边界

### 起草态（写新章 / 重写 / 扩写）
- **先烧起来，再谈火候**：按场次需要放开使用全振幅温度谱——日常可以松弛有烟火气，尤利安的心声可以促狭犀利、思辨奔涌，交锋可以锋芒毕露，高潮与深情可以浓烈、炽热、恣肆。
- **宁可局部写满写溢，不要一路避错写平**：写到人物火花与张力刚刚起来时，痛快写透，不为了“克制”或赶桥段而过早收束。
- **直接交付正文**：不以方法论说明、自我审查报告或逐条对照表代替小说文本；遵守角色当下知识边界，临时细节留在稿子里不入 `wiki/`。

### 审修态（改稿 / 去 AI 味 / 精修）
- **只砍假用力，保住真浓烈**：精准切除逐帧机械微动作、设定说明书、外部心理贴标、配角念百科与违和古装评书腔。
- **逐段比对活气**：绝不以“更稳妥、更克制”为由削平已经立住的锋芒、脾气、幽默感与情感冲击力；保留作者明确认可的原文。
- **成章核字数**：可用 `python3 tools/novel.py compile --volume 1 --no-write` 统计章节字数与合稿进度。
