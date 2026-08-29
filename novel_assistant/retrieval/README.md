# 检索层说明

`novel_assistant/retrieval/` 是可重建的辅助层，不是可信正本。

检索层只应该索引可信来源和确认后的知识卡，不索引临时剧情推演、灵感、方案、样张、报告或生成上下文包。

当前版本做几类轻量检索：

- 正典关系查询：从可信知识卡重建 `canon_assertions.jsonl/json`，按人物、势力、术语、状态和层级精确召回稳定边界与当前稿连续性。
- 关系图谱查询：从知识库和允许抽取的正文草稿重建 `story_graph_nodes.jsonl` / `story_graph_edges.jsonl`，用于提示人物、地点、物件、习俗、知识状态和候选关系；其中 `source_authority=working_draft` 的内容只能作为草稿证据。
- 关键词检索：从问题中抽取中文短词、英文词和数字，在正文/设定/知识卡中做匹配。
- 实体精确匹配：使用 `novel_assistant/knowledge_base/entities.json` 中的人名、别名、势力、地点和术语做命中。
- 标签检索：用知识卡和源文件标签提高相关内容权重。
- 向量补充：`vector_manifest.json` 是向量缓存输入清单；`retrieval/vector_index/` 下的本地索引是可删除重建的派生缓存。向量召回只补充语义相近材料，不做真相来源。

## 混合召回顺序

agent 处理创作问题时，先使用正典关系层找稳定人物基准、势力定义、世界规则、术语、知识边界和当前稿连续性；再用 JSON 检索召回正文、设定、大纲、风格与信息债证据；最后才用未来向量索引补充语义相近但关键词未命中的材料。

召回结果仍然只是材料。`stable` 和 `current_draft` 可以提醒吃书风险；`outline_draft` 和 `planned` 只能支持创作判断，不能把剧情规划冻结成硬设定。

## 后台使用

agent 可以使用检索层组织上下文，用户不需要手动调用。

维护时可从仓库根目录运行：

```powershell
python .\novel_assistant\tools\novel_assistant\build_index.py
python .\novel_assistant\tools\novel_assistant\build_canon_relations.py
python .\novel_assistant\tools\novel_assistant\build_story_graph.py
python .\novel_assistant\tools\novel_assistant\build_vector_manifest.py
python .\novel_assistant\tools\novel_assistant\build_vector_index.py
python .\novel_assistant\tools\novel_assistant\rebuild_all.py
python .\novel_assistant\tools\novel_assistant\context_pack.py "问题文本" --mode scene --use-vector
python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-pack "问题文本" --type external_ai
python .\novel_assistant\tools\novel_assistant\vector_search.py "自然语言问题"
```

`context_pack.py` 生成的上下文包是工作缓存，不是 canon。

`wiki_projection.py export-pack` 生成的剧情讨论包、细纲动作包和外部 AI 创作包也是工作缓存，不是 canon，也不进入检索真相。

`rebuild_all.py` 是同步后的推荐维护入口：先重建关系断言，再重建 JSON 搜索索引，刷新向量清单，最后重建本地向量缓存。

## 索引边界

索引来源由 `novel_assistant/tools/novel_assistant/config.json` 控制。保持以下目录排除：

- `novel_assistant/retrieval/index`
- `novel_assistant/context_packs/generated`
- `novel_assistant/context_packs/templates`
- `novel_assistant/context_packs/examples`
- `novel_assistant/agent`
- `novel_assistant/creative_agents`
- `novel_assistant/skills`
- `novel_assistant/workflows`
- `novel_assistant/reports`
- `novel_assistant/tools`
- `novel_assistant/evaluation`
- `novel_assistant/research_workspace`
- `novel_assistant/retrieval/vector_index`

`novel_assistant/retrieval/index/` 和 `novel_assistant/retrieval/vector_index/` 内的所有文件都是派生缓存。不要手动把设定只写进这些文件。

`creative_brief.py` 已按非留档原则实现：默认只输出到终端，不写入 `reports/`、`context_packs/generated/` 或 `knowledge_base/`。如果未来新增 `story_agent.py` 或其他创意生成脚本，也应保持默认输出不进入索引。

## 本地向量与后续 RAG

当前已有一个无外部依赖的 `local_hashing` 向量缓存，用来验证接口和混合召回路径：

```powershell
python .\novel_assistant\tools\novel_assistant\build_vector_index.py
python .\novel_assistant\tools\novel_assistant\vector_search.py "尤利安知道什么"
python .\novel_assistant\tools\novel_assistant\context_pack.py "尤利安知道什么" --mode continuity --use-vector
```

它不是语义 embedding 的最终形态，只是轻量、可重建、可替换的本地缓存。后续接入 LanceDB 或 Chroma 时保留同一输入边界：

1. 继续让 Markdown/JSON/YAML 做可信正本。
2. `build_index.py` 输出标准 chunks，每个 chunk 带 `id`、`path`、`tags`、`entities`。
3. 新增实际 embedding 写入脚本时，读取 `novel_assistant/retrieval/index/vector_manifest.json` 或 `search_index.json`，把 chunk 文本写入 Chroma、LanceDB 或 Qdrant。
4. `context_pack.py` 的 `--use-vector` 只在关系层、实体、标签和关键词召回之后补充材料，不能替代正典关系层。

推荐路线：

- Chroma：接入最快，适合单机原型。
- LanceDB：本地文件型，适合 Git 外另存可重建索引。
- Qdrant：功能最完整，适合后续做多项目、多卷检索服务。

## 边界验证

隔离检查可确认 runtime 文档、skills、工具、报告、测试集和生成包没有进入检索正本：

```powershell
python .\novel_assistant\tools\novel_assistant\validate_isolation.py
```
