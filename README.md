# 西幻史诗工作区

本仓库主要层级如下：

- `第一卷/`：第一卷剧情规划与细纲工作区。
- `第二卷/`：维利亚学院篇的卷级规划工作区。
- `设定集/`：四个分册由 Wiki 生成；`地图/` 保存独立维护的图稿与版本入口。
- `novel_assistant/knowledge_base/wiki/`：人物、世界、势力、地点和方法记忆的活动正本。
- `归档/`：旧稿、旧设定和外部参考，只供追溯，不参与当前规划与检索。

## 当前入口

- 世界历史与信仰：[世界通史](novel_assistant/knowledge_base/wiki/events/world_history.md)、[旧神与邪神信仰辨析](novel_assistant/knowledge_base/wiki/world/mechanisms/old_gods_and_corrupt_worship.md)、[矮人诸国与迁居群体](novel_assistant/knowledge_base/wiki/factions/dwarven_realms.md)。
- 当前世界地图：[受控底稿v3](设定集/地图/世界地图_受控底稿_v3/README.md)、[世界地理正本](novel_assistant/knowledge_base/wiki/locations/world_geography.md)。
- 东境地理与沿革：[地理与地名](novel_assistant/knowledge_base/wiki/locations/eastern_geography.md)、[形成史](novel_assistant/knowledge_base/wiki/events/eastern_march_formation.md)。
- 当前东境地图：[羊皮纸地图 v5](设定集/地图/东境_羊皮纸地图_v5.png)、[地图入口与版本说明](设定集/地图/README.md)、[领地／教区／沿革示意图](设定集/地图/东境_领地教区与沿革示意.html)。
- 世界地图：[羊皮纸表现图](设定集/地图/世界_羊皮纸地图_v1.png)、[已采用的空间底稿v3](设定集/地图/世界地图_受控底稿_v3/README.md)。
- 当前设定：[东境政治总案](novel_assistant/knowledge_base/wiki/world/mechanisms/imperial_pressure_on_east.md)、[战后秩序与监护争端](novel_assistant/knowledge_base/wiki/events/eastern_political_settlement.md)。
- [第一卷工作区状态](第一卷/README.md)：2026-10-25按作者审阅意见修订圣阿芒和平商议、代理截击与伯爵借谈判备战，粮运改接西方港口。醇谷已采用内容保留，失效行动连接撤回；米凯莱、故事集及具体谈判、高潮场面留待细纲。旧细纲与旧行动线仍为历史材料。

## 权威边界

- Wiki 与确认后的结构化知识卡是长期正本。
- `第一卷/大纲.md` 与 `第二卷/大纲.md` 分别保存对应卷已确认或明确标注状态的卷级剧情节点。
- `第一卷/细纲/` 内经作者确认后建立的文件是章节执行工作稿，其状态以 `第一卷/README.md` 为准。
- `第一卷/素材池.md` 提供素材，不自动拥有大纲效力。
- `设定集/` 的四个分册是可重建阅读视图；`地图/` 中经确认的图稿另行保存，由地理 Wiki 绑定，作为文字正本的视觉参考。
- `归档/` 内容全部失去活动版本效力。

重建知识派生层：

```powershell
python .\novel_assistant\tools\novel_assistant\rebuild_all.py
python .\novel_assistant\tools\novel_assistant\wiki_projection.py export-all
```
