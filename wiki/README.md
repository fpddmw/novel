---
id: wiki_readme
title: Wiki 知识库说明
kind: guide
status: reference
scope: project
aliases: [Wiki, 知识库Wiki, Markdown正本]
links: [meta_author_preferences, meta_creative_preferences, meta_worldbuilding_preferences, meta_agent_memory_policy, meta_style_guide]
updated: 2026-12-11
---
# Wiki 知识库说明

`wiki/` 是《西幻史诗》长期设定、人物档案、世界规则与创作偏好的**唯一活动正本**（不再维护双写 JSON 兼容卡）。

- 当前全书总纲见 [新版大纲.md](../新版大纲.md)，当前卷状态见 [第一卷工作区](../第一卷/README.md) 与 [第二卷工作区](../第二卷/README.md)。
- 派生阅读分册在 [设定集/](../设定集/README.md)，通过 `python3 tools/novel.py export` 自动生成，勿手工编辑分册。
- 页面写作规范与人物三档归档标准见 `novel-worldbuild` Skill（`.agents/skills/novel-worldbuild/references/wiki_authoring.md`）。

## 目录分工

- `characters/`：人物档案与分卷行动记录（按卷、按故事时间写在页后部，逐条标明状态）。
- `factions/`：势力、组织、家族、商队与政治阵营。
- `locations/`：城镇、地区与可进入场景的地点（地理正本绑定 [地图入口](../设定集/地图/README.md)）。
- `institutions/`：大学、教会机构、制度性组织与长期公共设施。
- `social_roles/`：社会角色类，用于临场实例化路人或校准正式人物的社会约束。
- `events/`：历史事件、远征、战争、政变、条约与重要开篇承接节点。
- `world/mechanisms/`：世界规则、魔法物理、权柄机制、经济物流与公共实践。
- `world/objects/`：药剂、遗物、器物、文书与秘藏物件。
- `world/life_order/`：历法、教区登记、村镇法庭与基层生活秩序参考。
- `meta/`：创作偏好、设定设计偏好、文风指南与记忆同步规则（不创造世界正典事实）。

## 页面状态与 Frontmatter 约定

每页顶部保留简洁 YAML frontmatter：`id`、`title`、`kind`、`status`、`scope`、`aliases`、`links`、`updated`（必要时保留 `source_refs` 记载历史参考出处；修订流水由 Git 提交历史承担）。

| `status` | 含义与导出规则 |
|---|---|
| `stable` | 作者确认的稳定设定或人物基线（强边界；导出进 `设定集/`） |
| `current_draft` | 当前活动正文直接确立的连续性事实（导出进 `设定集/`） |
| `outline_draft` / `planned` | 已采用但尚未落成正文的卷级规划（导出进 `设定集/` 并标明规划态） |
| `reference` | 创作偏好、文风指南与历史机制参考（`methodology` 不导出至设定集） |
| `pending_confirmation` / `observing` / `deprecated` | 待确认候选、观察项或已废条目（**不导出**至 `设定集/`） |

修改设定后运行 `python3 tools/novel.py export && python3 tools/novel.py check --export` 验证零断链、零别名冲突与导出同步。
