# 《西幻史诗》创作工作区

## 目录结构

- [新版大纲.md](新版大纲.md)：全书立意、核心基石、第一卷经过与二至六卷每卷一页（旧详述暂存于 [全书素材_第二至六卷.md](全书素材_第二至六卷.md)）。
- [第一卷/](第一卷/README.md)：第一卷活动工作区（大纲、全卷时间线、政治设计承接、编年史、参考样张与正文目录）。
- [第二卷/](第二卷/README.md)：维利亚学院篇的卷级规划工作区。
- [wiki/](wiki/README.md)：人物、世界机制、物件、势力、地点、机构、事件、社会角色与创作偏好的**唯一正本层**。
- [设定集/](设定集/README.md)：由 `wiki/` 自动导出的四个阅读分册（派生视图，非正本），以及独立维护的 [地图/](设定集/地图/README.md)。
- `tools/`：本地轻量写作 CLI（[novel.py](tools/novel.py)），提供校验、检索、上下文打包、设定集导出、引用追踪与正文合稿。
- `.agents/skills/`：按需加载的 Agent 协作 Skill（`novel-prose` / `novel-plot` / `novel-worldbuild` / `novel-sync`）。
- `归档/`：历次旧稿、旧设定与历史开发记录，仅供追溯，不参与活动检索。

## 常用命令

```bash
# 全量体检（断链、孤页、别名冲突、编码、相对链接、导出一致性）
python3 tools/novel.py check --export

# 检索 Wiki 与现行卷纲（支持 --hops 1 关联展开与 --json）
python3 tools/novel.py search "抑制药剂 假性潜伏" --hops 1

# 重建 设定集/ 四个阅读分册
python3 tools/novel.py export

# 查全库引用 / 批量刷新 updated 日期
python3 tools/novel.py refs term_suppressant

# 正文合稿与字数统计
python3 tools/novel.py compile --volume 1
```
