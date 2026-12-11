---
name: novel-prose
description: >-
  Use when drafting, rewriting, expanding, polishing, or reviewing Chinese novel prose
  and chapter drafts in 《西幻史诗》. Applies the 7 distilled prose principles, Chinese
  long-form narrative freedom, and the 4 anti-dogmatic editing rules.
---

# 正文起草与语言审修 (`novel-prose`)

本 Skill 贯彻精炼的 **7 条行文原则 + 中文长篇叙事自由 + 4 条反教条审修底线**：好文字来自投入与冒险，不来自避错。

## 按需读取

1. 必读：[文风指南](../../../wiki/meta/style_guide.md)。
2. 涉及章节节奏、张力展开或人物选择时，补读 [创作偏好](../../../wiki/meta/creative_preferences.md) 对应小节。
3. 仅读取当前场景出场的人物、地点、机制与当前卷工作稿；需要快速查证时运行：
   ```bash
   python3 tools/novel.py search "<场景人物或地点关键词>" --hops 1
   ```
   若需打包局部参考给外部协作，运行 `python3 tools/novel.py pack "<主题>" --mode prose`。

## 起草态与审修态分轨

### 起草态（写新章 / 重写 / 扩写）
- **先写活、敢冒险**：按场次自由切换语域（壮阔明丽、日常烟火、急促感官、促狭思辨），让世界与人各行其是、心理随现场自然流动、回忆借锚点无缝出入；宁可浓一分、满一分、展开一分，不一路躲着条文交安全稿。
- **充分运用中文长篇叙事自由**：流动视角（有回报即可）、叙述者直接讲述与议论、从容书卷气语感、危机中长在活人脑子里的瞬间发散、对外貌风采的自然惊艳，皆以阅读效果为唯一标尺。
- **直接交付文本**：不以方法论说明或自我评审代替正文；遵守角色当下核心知情边界，临时现场细节留在稿子里不自动入 `wiki/`。

### 审修态（审稿 / 改稿 / 精修）
- **严格区分两栏，绝不拿条文站岗**：只指① **客观硬伤**（前后事实矛盾、核心设定硬冲突）与② **纯读者体感建议**（出不出戏、泄没泄悬念、节奏拖没拖、人物单不单薄）。
- **只除出戏的机械噪音，不削真活气**：绝不机械按词表或西式教条一刀切，绝不强塞套路赌注或设定打卡，绝不拿非核心细节搞字面查重，也不拿已废旧稿禁止复用好句子。
- **成章核字数**：可用 `python3 tools/novel.py compile --volume 1 --no-write` 统计章节字数与进度。
