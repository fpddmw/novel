# 《西幻史诗》仓库说明

本仓库是《西幻史诗》的小说创作工作区。文风偏好、创作偏好、文风选本及旧前三章正文已于 2026-12-18 迁入 `归档/2026-12-18_文风偏好与旧章节/`（清理前快照见 commit `506d5b9`），当前仓库不设文风指南或写作风格要求。

## 语言与权威边界

- **语言分工**：中文负责创作讨论、正文、设定与审阅；英文仅用于文件名、YAML 字段键、CLI 参数与代码标识。
- **唯一正本**：[wiki/](wiki/README.md) 是长期人物、世界规则、势力、地点与事件的唯一正本（人物分卷经历记在对应人物页后部，逐条标明状态）。
- **卷级规划**：[新版大纲.md](新版大纲.md)、[第一卷/](第一卷/README.md) 与 [第二卷/](第二卷/README.md) 维护全书及各卷规划与正文目录。
- **派生与归档**：[设定集/](设定集/README.md) 为 `wiki/` 导出阅读视图，勿手工编辑；`归档/` 与 `.cache/` 不参与活动检索。

## 按任务按需加载

- **正文起草 / 改写 / 扩写**：激活 `novel-prose`，按场景查阅相关 Wiki 与对应卷工作稿，直接交付正文。
- **剧情讨论 / 大纲 / 细纲 / 审阅**：激活 `novel-plot`，查阅对应卷工作稿与相关 Wiki。
- **人物 / 势力 / 历史 / 机制设计**：激活 `novel-worldbuild` → 读 [设定设计偏好](wiki/meta/worldbuilding_preferences.md) 及对应 Wiki。
- **设定同步 / 一致性维护**：激活 `novel-sync` → 读 [记忆与同步规则](wiki/meta/agent_memory_policy.md) 并执行统一 CLI 校验。

## 持久化底线

- 讨论留在对话里，不擅自落盘；仅在作者明确要求写入或同步时修改正本，并在授权范围内一次性更新必要引用与派生层。

## 本地 CLI

```bash
python3 tools/novel.py search "关键词" --hops 1   # 检索 Wiki 与现行卷纲
python3 tools/novel.py refs <wiki_id>             # 查全库引用 / rename-id / touch
python3 tools/novel.py export                     # 重建 设定集/ 四个分册
python3 tools/novel.py check --export             # 校验断链、孤页、别名、相对链与导出同步
python3 tools/novel.py compile --volume 1         # 合稿与章节字数统计
```
