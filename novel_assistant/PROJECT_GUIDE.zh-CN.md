# 小说助手项目说明

这份文档解释当前 `novel_assistant/` 层到底在做什么，方便判断项目逻辑是否合理。它不是宣传 README，而是当前架构、工作流、脚本边界和维护方式的说明。

## 1. 这个系统是什么

`novel_assistant/` 是《西幻史诗》的本地写作助手层。

它不是一个自动写小说的系统，也不是一个会替作者决定剧情的数据库。它的目标是让写作助手 agent 在和作者讨论时更可靠地完成这些事：

- 找到真正会影响判断的项目上下文，而不是把所有材料都塞进回答里；
- 区分硬设定、当前正文连续性、大纲意图、历史参考和临时脑暴；
- 识别人物、家庭、机构、地点、物件、公共习俗、知识边界、章节出现等关系材料；
- 支撑剧情发散、逻辑审查、叙事执行审查、历史机制参考、角色声音判断、样张生成和确认后的设定同步。

可信正本仍然是仓库里的 Markdown/JSON/YAML。`retrieval/index/`、向量缓存、生成的上下文包、reports 和临时研究工作台都是可重建的辅助层。

## 1.1 文档职责

- `LANGUAGE_POLICY.md`：项目语言边界。创作判断、正文审查、人物声口、Wiki 正文和作者可读说明以中文为主；文件名、字段名、脚本名、id 和命令参数使用英文；史料研究中英双语。
- `README.md`：给作者和 agent 的快速入口，说明自然提问时系统大致如何使用。
- `PROJECT_GUIDE.zh-CN.md` / `PROJECT_GUIDE.md`：当前系统说明书，解释目录、边界、工具职责和维护方式。
- `ROADMAP.md`：后续开发路线总览，说明哪些方向值得继续做，以及大致优先级。
- `development_plans/`：具体开发线和审计记录。这里的文档不进入检索正本，只服务后续开发管理。
- `agent/` 与 `skills/`：运行时判断原则。它们影响 agent 如何回答问题，不是开发计划。

如果要判断“现在系统怎么工作”，读 Project Guide；如果要判断“接下来该开发什么”，读 Roadmap 和 `development_plans/`。

## 2. 目录分工

- `agent/`：agent 的总原则。核心文件是 `agent/orchestration.md`，用于指导 agent 如何组合能力，而不是写死流程。
- `skills/`：能力说明。它们不是可执行插件本体，而是 agent 阅读后应用的判断习惯。
- `knowledge_base/`：可信知识库，包括 Wiki、人物卡、势力卡、术语表、时间线、章节规划、知识边界、信息债、伏笔、来源注册、canon 分层策略和正文状态。
- `retrieval/`：派生检索层，包括搜索索引、关系断言、关系图谱和向量缓存。
- `context_packs/`：针对具体问题生成的临时上下文包。
- `tools/novel_assistant/`：Python 工具，用于重建索引、查询关系、组装上下文、同步确认后的 canon、检查隔离和生成报告。
- `reports/`：临时报告和工作台输出，不进入检索正本。
- `development_plans/`：后续开发计划，不进入检索正本。
- `evaluation/`：测试或回归提示，不作为运行时知识。
- `workflows/`：较旧的工作流参考。运行时应主要看 `agent/` 和 `skills/`。

## 2.1 当前开发记录

当前值得继续追踪的开发文档：

- `development_plans/wiki_automation_and_projection_v1.md`：已实现的 Wiki-first 自动化、持久化收件箱、Wiki 投影和维护报告方向。
- `development_plans/assistant_usability_audit_2026_06_01.md`：最近一次实际测试后的可用性审计，记录 Wiki 内容不足、正文候选噪音、宽泛创意检索偏粗、`style_lint.py` 局限、原历史工作台未联网、skill 工具支撑不均衡，以及“生成质感细节必须真的存在”的要求。
- `development_plans/reference_workbench_v1.md`：参照工作台 V1 的实现边界，说明历史、现代、科幻、职业流程和纯架空机制如何通过临时来源台账与综合报告支撑写作判断。
- `development_plans/historical_workbench_v1.md`：旧历史工作台兼容记录，后续新开发应优先更新参照工作台计划。

## 3. Canon 与来源权威

系统用两个概念标记材料性质：

- `canon_status`：材料处于什么状态，例如 `stable`、`current_draft`、`outline_draft`、`planned`、`reference`、`temporary`。
- `source_authority`：材料在判断中有多强的约束力，例如 `hard_canon`、`accepted_manuscript`、`working_draft`、`derived_candidate`、`reference`、`superseded`。

策略文件是 `knowledge_base/canon_layers.json`。

实际含义：

- 稳定世界规则、角色基线、势力定义、术语和已确认关系，是强约束。
- 当前正文连续性是真实的当前稿状态，但如果正文重构，它可以变化。
- 大纲和未来规划是创作材料，不是硬设定。
- 历史参考用于增强机制和质感，只有作者确认后才会变成设定。
- 脑暴、诊断、样张、生成上下文包和报告默认都是临时材料。

## 4. Skill 是判断模块，不是提示词装饰

`skills/*/SKILL.md` 定义的是 agent 应该如何思考。它们不是单纯的提示词模板，也不会自己自动执行；当前工作的 agent 需要阅读并应用它们。

当前能力包括：

- `project_context_retrieval`：只找会改变判断的上下文和反证。
- `creative_direction_brief`：比较成熟剧情方向，看原因、后果、压力、页面材料、审美效果和后续空间。
- `continuity_logic_check`：检查知识、动机、时间、资源、压力、能力和后果是否能让页面成立。
- `historical_reference_check`：把历史和物质文化机制当作想象资源，而不只是正确性过滤器。
- `reference_workbench`：用 Codex 联网查证、项目 Wiki 或内部设定来源，把历史、现代、科幻、职业流程和纯架空机制转成可追溯的参照、可信度、边界和可入文素材。
- `historical_workbench`：历史/物质文化方向的兼容入口，新问题优先理解为 `reference_workbench` 的一个领域模式。
- `detail_accountability`：让醒目的 AI 生成或强化细节拥有真实存在理由，而不是只靠似是而非的质感成立。
- `character_voice_alignment`：根据关系、知识、风险、地位和场景功能判断对话、沉默、动作和反应。
- `narrative_execution_review`：检查 prose 是否完成它应该完成的叙事功能。`style_lint_review` 只是旧兼容名。
- `prose_sample_generation`：在功能和边界清楚之后生成临时正文样张，并在交付前修掉常见 AI 写作路径依赖。
- `canon_sync_after_approval`：只有在作者明确确认或明确纠正稳定事实后，才写入 `knowledge_base/`。

重要边界：skills 应该塑造专业判断，不应该变成 agent 展示给作者看的清单。

## 5. 正常 agent 工作流

普通写作问题的理想路径是：

1. 读取 `agent/orchestration.md`。
2. 判断当前问题真正关心的页面功能。
3. 选择有用的 skill，而不是靠关键词触发。
4. 只检索会改变判断的上下文。
5. 把检索结果当证据，不当答案。
6. 比较或诊断少数真正重要的可能性。
7. 临时思考留在对话里。
8. 只有作者确认稳定细节时，才同步进 `knowledge_base/`。

作者不需要手动说“使用某某 skill”或“调用某某脚本”。自然提问应该就能触发 agent 自己判断。

## 6. 知识库

`knowledge_base/` 是主要持久层。

重要文件和目录：

- `wiki/`：Wiki-first 正本层，复杂设定、人物关系、世界质感、剧情线和方法论记忆优先写成 Markdown 页面。
- `entities.json`：实体词典，包括人名、别名、势力、地点和术语。
- `characters/*.json`：人物基线、声音倾向、场景规则和卷内状态。
- `factions/factions.json`：势力身份、逻辑、立场和规划用途。
- `glossary/glossary.json`：术语和使用约束。
- `chapter_plans/`：章节功能和规划位置。
- `timelines/` 与 `timeline_positions/`：事件顺序和章节状态。
- `knowledge_boundaries/`：谁知道、谁不知道、谁误读、谁低估了什么。
- `foreshadowing/`：伏笔、信息债、读者知识和 payoff 风险。
- `info_debts/`：开放信息债。
- `sources.json`：来源注册和来源状态。
- `manuscript_status.json`：哪些正文文件允许被关系图谱抽取，以及它们属于什么稿件状态。

知识库应保持克制。Wiki 可以承载更丰富的叙述性知识，但仍只保存稳定事实、有用边界、参考机制和方法论记忆，不保存每一次对话里出现的想法。

`wiki/meta/` 下的 agent memory 不是世界正典。它记录作者长期偏好和协作方法，例如“历史参考应提供质感与可写机制，而不只是纠错”。它不应记录单章修法、临时剧情方案或样张句子。

普通创作过程中不需要逐条打断作者确认持久化。可能值得长期保存的内容可以先进入 `reports/persistence_inbox/`，等待批量审阅；这个收件箱不进入检索，不是正典。Wiki 还可以导出到创作文件夹中的 `generated_*.md` 阅读视图，但这些导出文件也不是正本。

## 7. 检索层

当前检索是混合检索。

### 7.1 Canon 关系断言

工具：

```powershell
python .\novel_assistant\tools\novel_assistant\build_canon_relations.py
```

输出：

- `retrieval/index/canon_assertions.jsonl`
- `retrieval/index/canon_assertions.json`

这一层从可信知识文件重建精确断言。它适合查稳定边界、当前稿连续性、角色事实、势力事实、知识状态、章节引用、来源链接和带状态的大纲材料。

不要手动编辑这一层。

### 7.2 Wiki 索引

工具：

```powershell
python .\novel_assistant\tools\novel_assistant\build_wiki_index.py
```

输出：

- `retrieval/index/wiki_pages.jsonl`
- `retrieval/index/wiki_links.jsonl`

这一层从 `knowledge_base/wiki/` 的 Markdown 页面重建。Wiki 是人可读正本；JSONL 只是缓存。显式 Wiki 链接会帮助关系图谱和 context pack 找到人物、地点、机制、剧情线和方法论记忆之间的关系。

### 7.3 搜索索引

工具：

```powershell
python .\novel_assistant\tools\novel_assistant\build_index.py
```

输出：

- `retrieval/index/search_index.json`

它根据 `config.json` 的 `source_roots` 切分可信来源文件，同时排除 tools、skills、reports、生成上下文包、向量缓存、evaluation 和 development plans。

它支持：

- 关键词和中文 n-gram；
- 实体与别名匹配；
- 标签和路径权重；
- context pack 组装。

### 7.4 关系图谱

工具：

```powershell
python .\novel_assistant\tools\novel_assistant\build_story_graph.py
python .\novel_assistant\tools\novel_assistant\story_graph_query.py "自然语言问题"
```

输出：

- `retrieval/index/story_graph_nodes.jsonl`
- `retrieval/index/story_graph_edges.jsonl`

关系图谱是派生层。它包含这些节点类型：

- 人物；
- 地点；
- 势力；
- 物件；
- 习俗或重复实践；
- 术语；
- 章节；
- 事件。

它包含这些关系边：

- `appears_in_chapter`
- `located_at`
- `met_or_interacted_with`
- `works_at`
- `member_of`
- `family_or_household_of`
- `delivered_to`
- `owns_or_holds`
- `depends_on`
- `threatens`
- `knows`
- `does_not_know`
- `misreads`
- `publicly_observed`
- `rumored_about`
- `uses_practice`
- `constrained_by`
- `source_mentions`

图谱优先从结构化知识文件构建。它也会从 `knowledge_base/manuscript_status.json` 注册且允许抽取的正文文件中，保守抽取候选关系。

当前正文抽取使用通用中文结构，而不是项目专名：

- 家庭或职业关系：`X的儿子`、`X的女儿`、`X的学徒`、`X的侄女` 等；
- 公共重复实践：明确命名结构里的短标签，例如“今天是 X 日”；
- 物件候选：以 `箱`、`袋`、`包裹`、`信封`、`文书` 等结尾；
- 工作地点或场所候选：以 `铺`、`店`、`馆`、`坊`、`诊所`、`驿站` 等结尾；
- 送达或搬运候选：只有局部措辞支持“送到/搬到/运到某地”时才抽取。

当前抽取代码不包含 `铁匠`、`布莱克`、`邮差`、`托比`、`抑制药剂`、`第一章异常包裹` 这类项目专名。它宁可漏掉隐含代词关系，也不把猜测硬连成事实。

从正文草稿抽取出的关系是辅助证据，不是 canon。每条边都带 `source_authority`、`canon_status`、`source_path`、`source_field`、`confidence` 和 `node_status`。

### 7.5 向量层

工具：

```powershell
python .\novel_assistant\tools\novel_assistant\build_vector_manifest.py
python .\novel_assistant\tools\novel_assistant\build_vector_index.py
python .\novel_assistant\tools\novel_assistant\vector_search.py "自然语言问题"
```

当前后端：

- `vector_backend`: `local_hashing`
- 输出：`retrieval/vector_index/local_hash_index.json`

这还不是完整语义 embedding 库，而是轻量、可重建的接口层。它用于验证边界和查询路径。未来如果接入 Chroma、LanceDB 或 Qdrant，应从 `vector_manifest.json` 或 `search_index.json` 读取 chunk，并继续保持“缓存而非真相源”的定位。

向量召回只做补充。它应排在关系图谱、精确实体/别名、标签和关键词检索之后。

## 8. Context Pack

工具：

```powershell
python .\novel_assistant\tools\novel_assistant\context_pack.py "自然语言问题" --mode scene --use-vector
```

作用：

- 为具体问题组装相关原文摘录；
- 在可用时加入关系图谱命中；
- 显示 canon 边界和来源状态；
- 按材料地位分层展示：强边界、当前页面与现稿连续性、可变空间、规划材料、参照材料、声口文风；
- 可选地加入向量召回补充。

生成文件在 `context_packs/generated/`。它们是临时缓存，不进入检索正本。

`scene`、`continuity` 等 mode 只是检索提示，不是写死的用户工作流。

对宽泛创意问题，context pack 和 creative brief 会让当前稿状态、人物知识、稳定设定和信息债排在前面；大纲和未来规划仍会召回，但作为“规划材料”出现，不能直接把当前场景改造成大纲预设的效果。

## 9. 其他准备工具

`creative_brief.py`

- 为开放创作问题准备非持久材料；
- 默认只输出到终端；
- 使用与 context pack 相同的材料分层排序，减少未来大纲压倒当前页面判断的风险；
- 不应默认创建 decision pack。

`impact_analysis.py`

- 找出某个拟议改动会影响哪些材料；
- 不判断这个改动是否值得做。

`info_debt_report.py`

- 汇总信息债和 payoff 状态；
- 不负责重写剧情。

`voice_lookup.py`

- 检索角色声音和行为线索；
- 不把角色声音简化成口头禅。

`style_lint.py`

- 扫描表层 prose 风险，例如重复表达和解释性句柄；
- 只是 `narrative_execution_review` 的底层辅助，不替代叙事判断。

`reference_workbench.py`

- `prepare` 准备临时参照工作台、搜索问题和来源笔记模板；
- 适用于历史、现代、科幻、职业流程、机构制度、物流通信和纯架空世界机制；
- 当前 agent 使用 Codex 联网能力查可靠外部来源，或读取项目 Wiki/可信来源作为内部世界支撑；
- `source add/list/clear` 维护临时来源台账，避免手写 JSON；
- `synthesize` 把已检查来源整理成临时来源台账、可信度、机制、缺口、适配边界和可入文素材；
- 工具本身不直接联网，也不写入知识库；确认前所有输出仍是临时研究材料。

`historical_workbench.py`

- `reference_workbench.py` 的兼容包装；
- 默认使用历史/物质文化参照域；
- 保留旧报告路径 `reports/historical_workbench/`。

`detail_accountability.py`

- 生成临时创意细节责任报告；
- 扫描正文、样张或笔记中读者可能当成世界承诺的物件、符号、习俗、流程、文书、专业工具和历史感细节；
- 查找 Wiki、正典关系、实体词典和索引来源中的支撑证据；
- 输出“正式化、降调、替换、删除”的处理方向，但不替代 agent 判断，也不写入知识库。

`canon_sync.py`

- 把明确确认后的 canon 写入 `knowledge_base/` 下的 JSON 文件；
- 没有确认参数时拒绝写入；
- 成功同步后重建派生层。

`agent_memory.py`

- 把方法论级 agent 记忆写入 `knowledge_base/wiki/meta/`；
- 默认状态应是 `observing`，不等同于世界正典；
- 支持 `--dry-run`，用于验证目标路径和边界而不污染长期记忆。

`persistence_inbox.py`

- 把可能需要持久化的内容放入 `reports/persistence_inbox/inbox.jsonl`；
- 可以渲染批量审阅文档；
- 可以在作者明确批准后把候选提升为 agent memory 或 Wiki note；
- 收件箱本身不是知识库，不进入检索和向量缓存。

`wiki_projection.py`

- 从 Wiki 生成作者可读的派生参考文档；
- 默认输出到 `设定相关/generated_*.md` 和 `第一卷/generated_*.md`；
- 支持 managed block，只更新 `<!-- wiki:begin id -->` 与 `<!-- wiki:end id -->` 之间的内容；
- 不覆盖正文、设定原稿或大纲正文。

`wiki_maintenance.py`

- 输出 Wiki 维护报告；
- 检查断链、孤页、别名冲突、JSON/Wiki 漂移、正文候选关系和状态/范围风险；
- 报告在 `reports/` 下，不进入检索正本。

`validate_isolation.py`

- 检查 tools、skills、reports、生成上下文包、evaluation、development plans 和向量缓存是否误入检索正本。

`rebuild_all.py`

- 重建 Wiki 页面索引和链接缓存；
- 重建 canon 关系断言；
- 重建关系图谱；
- 重建搜索索引；
- 重建向量 manifest；
- 重建本地向量缓存。

## 10. 持久化规则

应该持久化：

- 已确认的世界规则；
- 稳定人物基线；
- 势力定义；
- 术语；
- 已确认关系约束；
- 已接受或当前正文状态；
- 明确批准的来源记录或世界机制。

默认不持久化：

- 脑暴；
- 候选大纲；
- 一次性历史机制；
- 诊断；
- prose 样张；
- 生成对话；
- 临时上下文包；
- reports；
- 未被选中的方案；
- 审查意见。

核心原则是：系统可以自由帮助生成和测试想法，但只有作者确认的内容才会变硬。

## 11. 当前实现局限

这套系统已经有用，但还不完整。

- Wiki 页面覆盖还不够，很多主要人物、势力、地点、术语和机制仍需要迁移成可读页面。
- Skills 依赖当前 agent 主动应用；它们不是自动调度器。
- 关系图谱比较保守，可能漏掉代词承接或隐含关系。
- 正文草稿抽取可能产生重复候选边，也可能产生低质量候选节点；这些只能作为待审证据。
- 宽泛创意问题已经接入材料分层排序，但仍依赖 agent 主动判断页面功能；未来还可以继续细化“为什么召回”的解释。
- 当前本地向量缓存不是完整语义 embedding。
- 参照工作台已经支持“联网查证后的来源台账与综合报告”，但真正联网仍由当前 agent 使用 Codex 联网能力执行；脚本负责整理和保存临时证据，不负责自动搜索互联网。历史工作台只是它的兼容入口。
- 参照工作台的来源台账现在区分来源地位：`external_reference` 外部参照、`project_canon` 项目正本、`project_draft` 当前草稿、`design_premise` 临时设计前提。这样史料类比、已确认设定、现稿连续性和本轮脑补不会混成同一种权威。
- `style_lint.py` 只是句面扫描，不代表完整叙事执行审查。
- 图谱关系是需要检查的证据，不是矛盾裁判。

这些限制一部分是故意保守，用来避免把未确认材料变硬；但它也意味着 agent 不能把脚本输出当成最终判断。

另一个重要边界是生成质感细节的责任问题。系统鼓励 agent 发明有沉浸感的物件、习俗、流程和符号，但醒目的细节不能只靠似是而非的神秘感存在。`detail_accountability.py` 现在可以帮助发现这类候选并查找支撑来源；最终仍由 agent 判断它应被正式化、降调、替换或删除。

## 12. 常用维护命令

确认 canon 修改后：

```powershell
python .\novel_assistant\tools\novel_assistant\rebuild_all.py
```

检查隔离：

```powershell
python .\novel_assistant\tools\novel_assistant\validate_isolation.py --json
```

查询关系图谱：

```powershell
python .\novel_assistant\tools\novel_assistant\story_graph_query.py "莱恩和维克多当前知道什么"
```

组装 context pack：

```powershell
python .\novel_assistant\tools\novel_assistant\context_pack.py "莱恩、维克多、托比收到异常包裹后会怎么对话" --mode scene --use-vector
```

生成临时参照工作台：

```powershell
python .\novel_assistant\tools\novel_assistant\reference_workbench.py prepare "科幻小说里轨道殖民地的日常消息延迟如何影响市井生活" --domain science
python .\novel_assistant\tools\novel_assistant\reference_workbench.py source add --title "来源标题" --url "https://..." --support-role external_reference --note "来源实际支持什么" --mechanism "可入文机制" --limit "适配边界"
python .\novel_assistant\tools\novel_assistant\reference_workbench.py synthesize "科幻小说里轨道殖民地的日常消息延迟如何影响市井生活"
python .\novel_assistant\tools\novel_assistant\historical_workbench.py prepare "文艺复兴早期小镇固定邮路如何影响市井生活"
python .\novel_assistant\tools\novel_assistant\historical_workbench.py synthesize "文艺复兴早期小镇固定邮路如何影响市井生活" --sources-json "source_notes.json"
```

审计醒目细节是否已有支撑：

```powershell
python .\novel_assistant\tools\novel_assistant\detail_accountability.py "第一卷/正文/01_石桥镇.md"
```

## 13. 如何判断当前代码逻辑是否合理

只要这些边界成立，当前架构就是合理的：

- Markdown/JSON/YAML 永远高于派生缓存；
- 临时创意材料不进入 `knowledge_base/`；
- 检索结果带来源状态，不隐藏它是 stable、draft、planned 还是 derived；
- 图谱抽取保持通用和保守，而不是为某个测试案例写死；
- 普通创作请求不要求作者手动命名脚本；
- 脚本只准备证据，真正创作判断仍由 agent 完成。

如果未来某个改动破坏这些边界，它可能会让系统看起来更自动化，但实际会降低写作系统的可信度。
## 近期更新：细节责任与参照工作台互操作

这次更新把“联动”实现为共享材料格式，而不是固定工作流。

- 顶层“历史工作台”已经抽象为 `reference_workbench.py` 参照工作台，适用于历史、现代、科幻、职业流程、纯架空世界机制等问题。
- `historical_workbench.py` 保留为兼容入口，默认使用历史/物质文化参照域。
- `reference_workbench.py source add/list/clear` 可以维护临时来源台账，让 agent 联网查到资料后顺手记录来源、来源地位、机制和适配边界，再用 `synthesize` 综合。
- `detail_accountability.py` 会在报告 JSON 中生成 `question_packets`，每个 packet 描述一个醒目细节为什么需要支撑、当前支撑状态如何、可能需要追问什么。
- 如果某个细节适合历史或物质文化考证，packet 会带上可选的 `workbench_question`。
- `reference_workbench.py prepare --question-packet ...` 和 `historical_workbench.py prepare --question-packet ...` 都可以读取这些 packet，生成临时研究工作台。
- 这不代表 agent 必须先跑细节审查再跑参照工作台。packet 只是让不同能力之间共享同一个问题形状，是否继续考证或继续内部世界设计仍由 agent 根据当前写作任务判断。
- 所有 packet、detail report、reference/historical workbench report 都在 `reports/` 下，属于临时材料，不进入检索正本，也不自动进入 Wiki。

常用命令：

```powershell
python .\novel_assistant\tools\novel_assistant\reference_workbench.py prepare "科幻小说里轨道殖民地的日常消息延迟如何影响市井生活" --domain science
python .\novel_assistant\tools\novel_assistant\reference_workbench.py source add --title "来源标题" --url "https://..." --support-role external_reference --note "来源实际支持什么" --mechanism "可入文机制" --limit "适配边界"
python .\novel_assistant\tools\novel_assistant\reference_workbench.py synthesize "科幻小说里轨道殖民地的日常消息延迟如何影响市井生活"
python .\novel_assistant\tools\novel_assistant\detail_accountability.py "第一卷/正文/01_石桥镇.md" --handoff-json "novel_assistant/reports/detail_accountability/detail_support_questions.json"
python .\novel_assistant\tools\novel_assistant\reference_workbench.py prepare --question-packet "novel_assistant/reports/detail_accountability/detail_support_questions.json"
python .\novel_assistant\tools\novel_assistant\historical_workbench.py prepare --question-packet "novel_assistant/reports/detail_accountability/detail_support_questions.json"
python .\novel_assistant\tools\novel_assistant\historical_workbench.py prepare --question-packet "novel_assistant/reports/detail_accountability/detail_support_questions.json" --detail "邮差日"
```
