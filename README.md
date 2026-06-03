# 西幻史诗创作助手

本仓库定位为一套“创作助手 agent 及其对应能力库”。

它包含两层内容：

- 原始创作材料：`第一卷/`、`楔子/`、`设定相关/`、`创作指令.md`。这些仍是正文、大纲和设定的可信来源。
- 创作助手层：`novel_assistant/`。这一层提供 agent 判断原则、可组合 skills、知识库、检索支撑和辅助报告。

## 如何使用

可以自然提问，不需要记工具名，也不需要按固定格式说“调用某工作流”。agent 会先判断当前文本或创作问题想在页面上完成什么，再决定是否需要检索项目材料、核查连续性与剧情因果、参考历史机制、比较剧情方向、对齐人物声口、生成样张、审查叙事执行，或提示可同步项。

这些能力不是触发规则。它们服务于具体判断：这一段是否真的推进了压力、信息、关系、气氛、误读、伏笔或后续行动条件。

## 核心原则

- skills 是专业判断习惯，不是提示词清单。
- agent 不按关键词套流程，而是按页面问题选择能力。
- 大纲、设定、知识库、检索结果和工具输出都是材料，不是答案。
- agent 可以尊重既有大纲，同时质疑某个局部设计是否适合当前页面。
- agent 应区分稳定设定、人物基准、势力定义、术语、当前稿连续性、剧情规划、参考材料和临时讨论。
- 不机械枚举所有可能风险；只指出真正影响效果的少数问题。
- 历史参考不只判断对错，也提供制度、物件、行为方式、生活质感和自然入文的材料。
- 正文样张默认是临时草稿，交付前应先修掉明显的 AI 生成痕迹。
- 临时剧情推演、诊断、史料参考、方案和正文样张默认不留档、不进索引。
- 只有明确确认的设定、人物关系、人物性格修正、规则、势力定义、伏笔、时间线、术语或章节口径，才允许同步进知识库。
- 作者明确修正或确认正典时，agent 应主动更新最小正确知识卡并重建派生层；表达仍像临时讨论时，只做极简确认。

## 目录入口

- `novel_assistant/agent/orchestration.md`：agent 的判断原则和能力组合方式。
- `novel_assistant/skills/`：独立能力库，每个 skill 记录一种可迁移的专业判断习惯。
- `novel_assistant/knowledge_base/`：可信知识层，只收确认后的设定和写作约束。
- `novel_assistant/retrieval/`：可重建关系断言、搜索索引和向量清单，只服务可信正本召回。
- `novel_assistant/tools/`：后台工具，供 agent 或维护时调用。
- `novel_assistant/reports/`：可删除、可重建的临时报告，不是正本。

## 后台工具

`creative_brief`、`context_pack`、`style_lint`、`impact_analysis`、`info_debt_report` 等工具是 agent 的后台支撑，不是用户必须手动执行的主流程。它们提供材料和信号，不替 agent 下创作结论。

维护时可以从仓库根目录运行：

```powershell
python .\novel_assistant\tools\novel_assistant\creative_brief.py "自然语言创作问题"
python .\novel_assistant\tools\novel_assistant\build_canon_relations.py
python .\novel_assistant\tools\novel_assistant\build_index.py
python .\novel_assistant\tools\novel_assistant\build_vector_manifest.py
python .\novel_assistant\tools\novel_assistant\rebuild_all.py
python .\novel_assistant\tools\novel_assistant\context_pack.py "问题文本" --mode scene
python .\novel_assistant\tools\novel_assistant\style_lint.py
python .\novel_assistant\tools\novel_assistant\info_debt_report.py
python .\novel_assistant\tools\novel_assistant\impact_analysis.py "某个拟议改动"
```

`creative_brief.py` 只输出到终端，用于准备上下文；不会保存临时推演。

`style_lint.py` 只是 `narrative_execution_review` 的底层句级扫描器。完整审查仍要先判断章节或段落想完成什么，再判断哪些写法阻碍了这个功能。

## 同步边界

知识库同步必须经过明确确认。在此之前，讨论中的剧情方案、史料推演、诊断结论和样张都只是工作材料。

`novel_assistant/retrieval/index/` 中的关系断言、搜索索引和向量清单都是可删除、可重建的辅助层，不是可信正本。
