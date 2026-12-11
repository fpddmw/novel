# 《西幻史诗》写作协作规则

本仓库是《西幻史诗》的小说创作工作区。所有人物、关系、剧情、世界设计与审阅均以[有限认识与具体创作](wiki/meta/creative_preferences.md#根本原则有限认识与具体创作)为根本要求，由单一写作协调者直接判断并交付，不恢复角色扮演多代理或僵化流程门禁。

## 语言与权威边界

- **语言分工**：中文负责创作讨论、正文、设定与审阅判断；英文仅用于文件名、YAML 字段键、CLI 参数与代码标识；史料查证可中英双语检索但以中文落笔。
- **唯一正本**：[wiki/](wiki/README.md) 是长期人物、世界规则、势力、地点、事件与创作偏好的唯一正本（人物分卷经历记在对应人物页后部，逐条标明状态）。
- **卷级规划**：[新版大纲.md](新版大纲.md)、[第一卷/](第一卷/README.md) 与 [第二卷/](第二卷/README.md) 维护全书及各卷规划与正文；规划不因被读取而自动升格为已发生事实。
- **派生与归档**：[设定集/](设定集/README.md) 为 `wiki/` 导出阅读视图，勿手工编辑；`归档/` 与 `.cache/` 不参与活动检索。

## 按任务按需加载（Skills & 偏好正本）

不要每次全量读取所有偏好文档，只加载当前任务对应的 Skill 与必要正本（已读未变可复用）：

- **正文起草 / 扩写 / 语言修订**：激活 `novel-prose` → 读 [文风指南](wiki/meta/style_guide.md) 及当前场景相关 Wiki。
- **剧情讨论 / 大纲 / 细纲 / 审阅**：激活 `novel-plot` → 读 [创作偏好](wiki/meta/creative_preferences.md) 及对应卷工作稿。
- **人物 / 势力 / 历史 / 机制设计**：激活 `novel-worldbuild` → 读 [设定设计偏好](wiki/meta/worldbuilding_preferences.md) 及对应 Wiki。
- **设定同步 / 一致性维护**：激活 `novel-sync` → 读 [记忆与同步规则](wiki/meta/agent_memory_policy.md) 并执行统一 CLI 校验。

## 协作与持久化底线

- **匹配产物与规模**：讨论留在对话里，不擅自落盘；要讲故事或写正文时直接交付文本，不用长篇流程表、打分或反思代替创作；保留作者明确认可的原文。
- **独立判断，克制局部纠正**：提出具体构思与取舍代价，不把一次局部修法扩大为全书禁令；偏好用于判断具体文字，不当生成段落的打勾清单。
- **同步授权**：探索性认可只支持继续讨论或试写；仅在作者明确要求写入或同步时修改正本，并在授权范围内一次性更新所有必要引用与派生层。

## 本地 CLI

```bash
python3 tools/novel.py search "关键词" --hops 1   # 检索 Wiki 与现行卷纲
python3 tools/novel.py refs <wiki_id>             # 查全库引用 / rename-id / touch
python3 tools/novel.py export                     # 重建 设定集/ 四个分册
python3 tools/novel.py check --export             # 校验断链、孤页、别名、相对链与导出同步
python3 tools/novel.py compile --volume 1         # 合稿与章节字数统计
```
