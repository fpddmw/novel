# 小说助手项目说明

这份文档说明当前 `novel_assistant/` 的运行架构、知识边界和维护方式。

当前版本已经从旧的 skill 中心模式切换到三类 creative agent 协作模式。旧 `skills/` 和 `workflows/` 不再是默认运行入口。

## 1. 系统目标

`novel_assistant/` 是《西幻史诗》的本地写作助手层。它不是自动写小说的系统，也不是剧情数据库。

它的目标是让助手在自然创作对话中更可靠地：

- 控制创作推进粒度，避免一口气生成长而松散的大纲或正文；
- 让角色行动成为剧情活性的第一来源，而不是让机制、审查或资料压过人物；
- 只检索会改变当前小单位判断的上下文；
- 区分稳定 canon、当前正文连续性、大纲意图、参照资料和临时脑暴；
- 在作者确认后维护知识库和派生检索层。

## 2. 当前运行架构

运行时只保留三类 agent：

- `main_coordinator`：主协调。理解用户目标，决定产物类型和最小推进单位，检索知识库，按需使用工具，调用角色行动 agent，并整合最终文本。
- `character_action`：角色行动。每个在场人物一个实例，直接扮演这个人物在当前场景中的行动、观察、误判、沉默、对白、身体反应和现实交互。
- `final_pass_gate`：通过门。只做短通过性判断，不修补文本。不通过则退回主协调重做当前小单位。

不要默认创建历史、氛围、场景、细节、对话、大纲、时间压力、信息流或审查 agent。这些都是主协调的内置判断或工具使用能力。

运行协议见：

- `agent/orchestration.md`
- `creative_agents/collaboration_protocol.md`
- `creative_agents/main_coordinator.md`
- `creative_agents/character_action.md`
- `creative_agents/final_pass_gate.md`

## 3. 工作方式

普通创作请求的理想路径：

1. 主协调判断用户要的产物类型：讨论、脑暴、细纲深化、正文、对白草演、修订、设定说明或 canon 同步。
2. 主协调确定当前最小单位：一轮交锋、一个动作后果、一个段落转折、一个 beat、一个局部机制决定。
3. 主协调只取必要上下文：人物当前知道什么、关系状态、场景位置、硬设定、当前压力、不能提前揭露的信息。
4. 如果角色行为应驱动该单位，调用对应角色行动 agent。
5. 主协调按需直接使用工具或资料：历史、制度、工艺、医学、魔法机制、关系图谱、上下文包等。
6. 主协调整合为用户请求的产物。
7. 通过门只判断通过或失败；失败时整段退回重做，不在坏文本上补心理、补设定、补象征意义。

多智能体调用必须是角色行动调用。允许的是“艾琳娜行动 agent”“莱恩行动 agent”“某个车夫行动 agent”这类具体在场人物；不允许创建“商队日常质感 agent”“历史细节 agent”“氛围 agent”“对白 agent”“大纲 agent”。如果需要商队、路况、账本、历史或制度材料，主协调直接查资料并压缩成当前人物处境。

角色行动 agent 不应被要求列 6-10 个短场景种子，也不应被要求展示“善良、教养、轻快、被宠爱”等标签。正确做法是给它一个具体时刻、一个可见压力和一个禁止边界，让它输出此刻的一次行动、可选一句话、未说出口的回避和小后果。

核心原则：

> 主协调控制目标和边界，角色行动产生剧情活性，通过门只判生死；知识、历史、机制和细节都是主协调按需使用的材料，不拆成常驻创作 agent。

## 4. 目录分工

- `agent/`：当前运行入口。
- `creative_agents/`：三类 agent 的协议和职责。
- `knowledge_base/`：可信知识库，包括 Wiki、人物卡、势力卡、术语表、时间线、章节规划、知识边界、信息债、伏笔、来源注册、canon 分层策略和正文状态。
- `retrieval/`：派生检索层，包括关系断言、搜索索引、关系图谱和向量缓存。
- `context_packs/`：针对具体问题生成的临时上下文包和外部协作导出包。
- `tools/novel_assistant/`：重建、检索、同步、参照工作台、报告和验证工具。
- `reports/`：临时报告和工作台输出。
- `evaluation/`：非运行时回归用例。
- `development_plans/`：开发计划和审计记录。
- `skills/`：旧 skill 文件已从运行树删除，只保留退役说明。
- `workflows/`：旧流程文件已从运行树删除，只保留退役说明。

## 5. Canon 与来源状态

可信正本是仓库里的 Markdown/JSON/YAML。派生层永远不是正本。

材料地位：

- 稳定世界规则、角色基线、势力定义、术语和已确认关系是强约束。
- 当前正文连续性是真实的当前稿状态，但正文重构时可以变化。
- 大纲、章节规划和未来 payoff 是创作材料，不是硬命令。
- 历史参照和机制研究用于增强质感和可写性，只有作者确认后才进入 canon。
- 角色扮演输出、脑暴、诊断、样张、上下文包和报告默认都是临时材料。

确认 canon 修改后运行：

```powershell
python .\novel_assistant\tools\novel_assistant\rebuild_all.py
```

## 6. 检索层

检索层是混合检索：

- `build_canon_relations.py` 重建 canon 关系断言。
- `build_wiki_index.py` 重建 Wiki 页面索引。
- `build_story_graph.py` 重建关系图谱。
- `build_index.py` 重建 JSON 搜索索引。
- `build_vector_manifest.py` 和 `build_vector_index.py` 重建本地向量缓存。
- `context_pack.py` 为具体问题生成临时上下文包。
- `wiki_projection.py export-pack` 生成可交给本地讨论、剧情/大纲规划或外部网页 AI 的临时协作包。

`creative_agents/`、`agent/`、`skills/`、`workflows/`、`reports/`、`tools/`、`evaluation/`、`development_plans/` 和生成上下文包都应排除在检索真相层之外。

## 7. 工具边界

工具是主协调 agent 的能力，不是独立创作 agent。

常用工具：

- `context_pack.py`：取当前问题相关上下文。
- `wiki_projection.py export-pack`：导出三类临时包，`scene` 面向细纲动作层，`plot` 面向剧情/大纲讨论，`external_ai` 面向外部 AI 正文或对白草演。
- `reference_workbench.py`：准备临时参照工作台、来源台账和综合报告。
- `historical_workbench.py`：历史/物质文化方向的兼容包装。
- `voice_lookup.py` / `voice_audit.py`：角色声口和表层对白风险证据。
- `style_lint.py`：句面扫描，不代表完整审查。
- `detail_accountability.py`：醒目细节支撑扫描，不是强制审查流程。
- `canon_sync.py`：明确确认后同步 canon。
- `rebuild_all.py`：确认同步后重建派生层。
- `validate_isolation.py`：检查非正本材料没有进入检索真相。

工具输出是材料，不是答案。主协调必须压缩成当前小单位能使用的约束。

导出包默认写入 `novel_assistant/context_packs/generated/`，不得自动进入 Wiki、canon 或检索真相。典型命令：

```powershell
python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-pack "铁匠铺 布莱克 莱恩 城市工坊来信" --type plot
python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-pack "铁匠铺 布莱克 莱恩 城市工坊来信" --type external_ai
```

## 8. 旧 Skill 和 Workflow 状态

旧 `skills/*/SKILL.md` 和 `workflows/*` 已从当前运行树删除。checkpoint 提交保留了删除前版本，以便需要时追溯。

它们不再作为默认运行入口、触发清单、审查流程或输出格式。若其中某条原则仍然有用，应迁移到：

- `creative_agents/main_coordinator.md`
- `creative_agents/character_action.md`
- `creative_agents/final_pass_gate.md`
- 工具文档

不要继续新增 runtime skill 或固定 workflow。

## 9. 判断当前架构是否合理

当前架构合理的证据：

- 普通创作请求不要求作者命名 skill 或工具。
- 主协调一次只推进一个小单位。
- 角色行动能自行与现实互动，而不是执行道具菜单。
- 历史、机制和知识库支撑不会抢走场景主轴。
- 审核只判通过/失败，不修补弱文本。
- 临时材料不进入知识库或检索真相。
- 派生缓存可重建，源文件始终优先。
