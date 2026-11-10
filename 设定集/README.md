# 《西幻史诗》设定集

本目录的以下四个分册由 `novel_assistant/knowledge_base/wiki/` 自动生成，内容互不重复：

1. `01_人物.md`：人物与人物群体。
2. `02_世界规则与物件.md`：世界机制、实践、术语与物件。
3. `03_势力地点与制度.md`：势力、地点、机构与社会角色。
4. `04_剧情线与事件.md`：剧情线、剧情装置与事件。

生成分册是阅读视图，不是维护正本；请勿手工修改生成分册。页面状态中，`stable` 是稳定设定，已经采用的 `planned` 和 `outline_draft` 内容仍按规划材料阅读；人物页的整体状态不覆盖其分卷小节状态。

导出排除 `pending_confirmation`、`temporary`、`observing` 和 `deprecated` 条目，也省略正文中明确标注“待确认方案”“工作提案”等的候选段落，并在原处提示回查 Wiki。混合段落中的已定内容仍可从来源查看。聊天中的新构想不会因为导出而进入设定；确认与写回由作者授权另行处理。

每条内容附可点击的 Wiki 来源，正文中的本地链接按分册所在位置转换。分册仅汇总 Wiki，不替代各卷大纲、细纲和正文。

## 地图

[地图入口](地图/README.md)提供按作者授权更新的[东境羊皮纸地图 v5](地图/东境_羊皮纸地图_v5.png)，以及可切换领地、教区和沿革的[关系示意图](地图/东境_领地教区与沿革示意.html)。地图作为独立图稿维护，由[东境地理正本](../novel_assistant/knowledge_base/wiki/locations/eastern_geography.md)登记采用版本；分册导出不会覆盖图稿。

世界地图采用[受控底稿v3](地图/世界地图_受控底稿_v3/README.md)，包含世界政治图、地形图、维利亚与南方通道详图及可编辑SVG；采用范围与空间正本见[已知世界地理与地图](../novel_assistant/knowledge_base/wiki/locations/world_geography.md)。

世界图另有[羊皮纸表现版](地图/世界_羊皮纸地图_v1.png)与[可编辑空间底稿v3](地图/世界地图_受控底稿_v3/README.md)，均从地图入口查看。

正式同步 Wiki 后运行 `rebuild_all.py`，会同时更新知识索引与这四个分册。需要单独导出时运行：

```powershell
python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-all
```

只检查是否与当前 Wiki 一致，不改动文件：

```powershell
python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-all --check
```

内容未变时保留文件及原生成日期；遇到未覆盖的新分类或无效页面会报错，避免静默漏项。定期维护也使用同一检查和导出入口，仅更新已获授权维护的阅读版，不自动确认剧情或更改地图。

维护范围依据：作者于2026-10-18确认修正导出、定期更新设定集，并明确尚未确认的剧情不写入。
