# 知识库说明

> 2026-09-25状态：东境政治已重构。第一卷原大纲、细纲、行动线及相应兼容卡片整体待重写，退出活动剧情检索；从第一卷/README.md进入新的政治正本。东境教会权力、教会领地与政治沿革已于2026-09-26接续深化。


当前东境图稿由[地理正本](wiki/locations/eastern_geography.md)绑定为羊皮纸地图v5；图稿与领地、教区、沿革示意图见[地图入口](../../设定集/地图/README.md)。

本目录是 novel_assistant 的可信知识层。设定、人物基准及其分卷行动记录、势力定义、术语和关系以 `wiki/` 为主要维护正本，分卷记录逐项保留状态；结构化 JSON 只在需要精确表格、实体别名或工具兼容时保留。

`canon_layers.json` 和 `sources.json` 说明这些材料的正典地位。Markdown/JSON/YAML 是可信正本；`retrieval/index/` 里的关系断言、搜索索引和未来向量缓存都是派生层，可以删除后重建。

`wiki/` 是 Wiki-first 正本层。旧版长篇设定已移入 `归档/旧版设定/`，不进入活动检索；若归档内容与 Wiki 冲突，以 Wiki 为准。旧 JSON 卡片继续作为兼容层，但不应另行发展成第二套长篇设定。

Wiki 之外还有两个辅助层：

- `novel_assistant/reports/persistence_inbox/`：低权威持久化候选收件箱，只用于批量审阅，不进检索，不是正典。
- `设定集/`：从 Wiki 导出的作者与外部读者阅读视图，已从检索源排除，不是正本。

## 贤者结社与智慧侧隐秘史（2026-10-02）

[智慧之神与贤者结社的形成](wiki/events/hidden_history_sages.md)保存已确认的历史框架；[贤者结社](wiki/factions/sages_fellowship.md)维护松散共同体、学问与身份、席位增减和推荐接替的关系。[维利亚现任校长](wiki/characters/vilia_rector.md)为自然科学大贤者，[阿纳斯塔西奥斯](wiki/characters/anastasius.md)为神学大贤者，当代矮人成员属于数理之学。智慧共鸣机制、人物后续行动与相关大纲已同步，具体纪年、完整名单、能力及接替细节继续深化。

## 世界政治形成史与精灵称谓（2026-09-29）

- [[event_imperial_continuity_and_states|帝国延续与诸国形成史]]：精灵古帝国、飞升内战、西部和约、人类帝国建立与南方半岛战争。
- [[world_political_order|世界政治格局与国家归属]]：当代力量、独立王国、地图尺度与未定范围。
- [[faction_elven_polities|精灵帝国与木精灵诸国]]：按所属政治共同体区分；帝国林地行省的精灵同属高等精灵。
- [[faction_southern_states|南方诸国与城市国家]]：拥有乡村、附属城市和海外权利的领土国家。

世界地图已采用受控底稿v3，[[loc_world_geography|已知世界地理与地图]]维护总体海陆、维利亚西南的木精灵王国、帝国内矮人王国与南方通道，并提供当前图稿入口。正式国名和精确封界继续细化。旧巴隆预设及世界地图v1撤下，v2保留为历史试稿；东境地方图稿已更新为v5，白河与白河伯国标注沿用最新正本。

## 偏好与协作记忆

[作者偏好入口](wiki/meta/author_preferences.md)按任务指向[创作偏好](wiki/meta/creative_preferences.md)、[设定设计偏好](wiki/meta/worldbuilding_preferences.md)和[文风指南](style_samples/style_guide.md)。各文档维护自己的范围，人物与机制事实仍归对应 Wiki，章节修法归卷别材料。偏好的稳定状态不代表世界正典；指南和样张也不会因检索命中而升格。

运行入口只保存协作与读取规则，不再复制完整偏好。持久化规则以[记忆与同步规则](wiki/meta/agent_memory_policy.md)为统一来源。候选收件箱仅在作者要求保留候选时使用，不能以低权威状态绕过写入授权。

## 目录职责

- `characters/`：人物兼容卡，只记录稳定人物基线、长期关系、秘密、说话方式和禁写规则；分卷任务、位置与行动的主要记录在对应人物 Wiki 后部，兼容卡按工具需要引用或同步。
- `factions/`：势力与组织兼容卡，只记录长期利益、资源和行动逻辑；某一卷中的临时联盟、派遣与具体立场由卷别工作文档维护。
- `timelines/`：事件顺序，服务连续性审查和场景定位。
- `timeline_positions/`：按章节记录人物位置、接触对象和关系变化。
- `foreshadowing/`：已埋伏笔、兑现位置、写作风险。
- `info_debts/`：信息债务表，记录伏笔埋点、读者所知、角色所知和预计兑现。
- `knowledge_boundaries/`：角色知识边界表，按章节记录知道、不知道、误以为。
- `voice_library/`：人物声口库，记录说话倾向、典型反应、禁用表达和互动边界。
- `glossary/`：专名、别名、口径统一。
- `chapter_plans/`：章节功能、地点、钩子和关键人物。
- `style_samples/`：风格纪律、样本引用和生成时的硬约束。
- `wiki/`：作者可读的 Markdown Wiki，承载复杂设定、世界质感、剧情线和 agent 方法论记忆。
- `sources.json`：原始材料与知识卡的引用关系。
- `manuscript_status.json`：正文文件状态，区分已接受正文、工作草稿、规划材料和废稿。
- `entities.json`：检索层使用的人名、地名、势力、术语词典。
- `canon_layers.json`：正典分层、状态含义、同步边界和派生层规则。

## 正典分层

- `stable`：稳定设定、人物基准、势力定义、术语、世界规则和经确认的关系边界。
- `current_draft`：当前稿已经发生或由正文直接支撑的连续性事实，可随正文修订而更新。
- `outline_draft` / `planned`：细纲、规划、预计伏笔兑现和章节功能，只是创作判断材料，不是硬规则。
- `reference`：文风样本、历史机制或审稿原则，用来帮助判断，不直接生成设定事实。
- `pending_confirmation`：对话中可能要入库但仍不明确的信息，默认留在对话里。
- `temporary`：剧情探索、样张、工具报告、上下文包、审稿判断和一次性研究讨论，不进入知识库和关系层。

卡片顶部的 `canon_layer` / `canon_status` 是文件级默认值；文件内部的记录级 `status` 会由关系层重建脚本继续细分。例如时间线、位置表和知识边界可同时包含当前稿事实与规划材料。

关系图谱还会记录 `source_authority`，用于区分“这条关系来自哪里”：

- `hard_canon`：硬设定、人物基准、势力定义和术语。
- `accepted_manuscript`：作者确认已经成立的正文。
- `working_draft`：正文工作稿，只能进入候选缓存，不能进入主关系图。
- `derived_candidate`：从规划、草稿或自动抽取得到的候选。
- `reference`：文风、史料或审稿参考。
- `superseded`：废稿或被覆盖材料，默认不进入图谱。

## 维护规则

1. 正文、大纲、设定原稿仍放在原目录，知识库只做引用和提炼。
2. 新增复杂人物、地点、机制、剧情线或方法论记忆时，优先补充 `wiki/`；需要兼容旧工具的实体名、别名或精确表格，再补充对应 JSON。
3. 不确定的信息用 `pending_confirmation` 或留在对话中，不要写成既定事实。
4. 第一卷当前稿连续性以最新正文为准；大纲和后续规划提供方向，但不替代局部页面判断。
5. 所有索引文件都可以重建，不把手写设定只放在 `novel_assistant/retrieval/index/` 中。
6. AI 样张里的临时人物、地点、物件、习俗、称谓或台词不得自动写入人物卡、时间线、术语表或关系层。
7. 正文工作稿的自动抽取结果只写入 `novel_assistant/retrieval/index/manuscript_relation_candidates.jsonl`，用于提示可能值得审阅的关系；主关系图不直接使用这些候选。

## 作者确认与主动同步

作者可以用自然语言确认或纠正设定，例如“这个版本作为正式设定”“把这个写进知识库”“刚才你理解错了，某人的稳定性格其实是……”。agent 应主动判断最小正确正本层，而不是要求作者手动改文件。

作者授权后，人物 Wiki 同时维护人物基线和分卷行动记录。当前任务、临时委任、某次婚礼或冲突中的立场、合作行为、当下知识与预计行动，均可在人物页后部按卷、按故事时间保存，并注明来源及各自的 stable、current_draft、outline_draft 或 planned 状态。无需等到正文写出或产生永久变化。卷别工作文档维护整体经过与场景编排，具体规则见记忆与同步规则。

持久化授权与更新方式统一按[记忆与同步规则](wiki/meta/agent_memory_policy.md)执行。作者明确要求同步、整理或确认稳定内容后，完成该范围内必要的正本、入口、兼容来源与缓存更新，无需再次逐文件确认。对方向的认可、继续讨论或允许试写不自动等于稳定设定授权。

如果表达仍像探索，例如“这个方向也许不错”“可以先这样试试”，默认留在对话或相应工作稿中；不为是否沉淀记忆而打断普通讨论。只有当前任务确实需要决定未明内容的持久化归属时，才澄清该部分。

可用辅助工具：

```powershell
python .\novel_assistant\tools\novel_assistant\canon_sync.py route "作者确认或纠正文本" --confirmed
python .\novel_assistant\tools\novel_assistant\canon_sync.py apply --path "novel_assistant/knowledge_base/characters/ryan.json" --field "scene_rules" --mode append --value "确认后的稳定边界" --confirmed --reason "作者明确修正人物基准"
```

`route` 只给同步位置建议；真正写入仍由 agent 选择最小正确文件。`apply` 只编辑 `knowledge_base/` 下 JSON，并在写入后默认运行派生层重建。

## 重建命令

从仓库根目录运行：

```powershell
python .\novel_assistant\tools\novel_assistant\rebuild_all.py
```

该命令会从可信正本重建：

- `novel_assistant/retrieval/index/wiki_pages.jsonl`
- `novel_assistant/retrieval/index/wiki_links.jsonl`
- `novel_assistant/retrieval/index/canon_assertions.jsonl`
- `novel_assistant/retrieval/index/canon_assertions.json`
- `novel_assistant/retrieval/index/story_graph_nodes.jsonl`
- `novel_assistant/retrieval/index/story_graph_edges.jsonl`
- `novel_assistant/retrieval/index/manuscript_relation_candidates.jsonl`
- `novel_assistant/retrieval/index/search_index.json`
- `novel_assistant/retrieval/index/vector_manifest.json`
- `novel_assistant/retrieval/vector_index/local_hash_index.json`（本地向量缓存，可删除重建）

## Wiki 辅助命令

```powershell
python .\novel_assistant\tools\novel_assistant\persistence_inbox.py render
python .\novel_assistant\tools\novel_assistant\wiki_maintenance.py
python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-all
python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-pack "剧情/大纲问题" --type plot
```

- `persistence_inbox.py` 在作者要求保留候选时使用，等待批量审阅，不代表正典同步。
- `wiki_maintenance.py` 输出 Wiki 断链、孤页、别名冲突、JSON/Wiki 漂移和正文候选关系报告。正文候选来自单独候选缓存，不代表主关系图可用事实。
- `wiki_projection.py` 把 Wiki 导出为创作文件夹里的阅读视图，也能用 `export-pack` 生成剧情讨论包、细纲动作包或外部 AI 创作包；这些导出文件都不是正本。

## 不入库材料

剧情探索、方向比较、历史研究工作台、联网查证摘记、连续性候选报告、样张、审稿判断、测试题、上下文包和工具输出默认都不进入本目录。历史机制只有在作者明确确认它成为世界规则、长期习俗、制度设定或来源记录后，才通过正典同步进入相应正本层。


## 公国与皇室接续（2026-09-26）

当前基线为地方公国形成及皇室分别支持、保护地方力量：维恩要求将三皇室直封伯国纳入公国，取得地区裁判执行、和平与共同义务的持续权力；主教领、修院、诺尔哈芬保留特殊地位。皇帝病重、皇储摄政，皇储支持帝国承认，利奥波德经营反对者保护。见[政治总案](wiki/world/mechanisms/imperial_pressure_on_east.md)。

原统一朝廷行政反方案已撤换，[洛伦兹](wiki/characters/lorenz.md)作为利奥波德公开代言人的身份、法律信念与反对叛乱的立场已确认，旧稿合作行为按原状态恢复在人物页后部；具体委任与行程继续设计。新卷的白河接掌、支持汇集、贵族盟约与抗命方向见[第一卷政治设计承接](../../第一卷/政治设计承接.md)，尚未编排具体行动日期和首次暴力。

## 人物分卷记录接续（2026-09-27）

人物 Wiki 后部可按卷、按故事时间维护已经授权保存的任务、合作与行动，各条分别标明事实或规划状态。第一卷整体重写继续进行；洛伦兹旧行动线中已经确认的合作行为已提取至人物页，不因旧大纲退出检索而丢失。四方利益、反叛边界与草原误判也已同步，具体入口为[洛伦兹人物记录](wiki/characters/lorenz.md#分卷经历与行动)及[第一卷政治设计承接](../../第一卷/政治设计承接.md)。
