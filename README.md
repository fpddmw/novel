# 西幻史诗工作区

本仓库主要层级如下：

- `第一卷/`：第一卷剧情规划与细纲工作区。
- `第二卷/`：维利亚学院篇的卷级规划工作区。
- `设定集/`：四个分册由 Wiki 生成；`地图/` 保存独立维护的图稿与版本入口。
- `novel_assistant/knowledge_base/wiki/`：人物、世界、势力、地点和方法记忆的活动正本。
- `归档/`：旧稿、旧设定和外部参考，只供追溯，不参与当前规划与检索。

## 当前入口

- [全书总纲](新版大纲.md)：立意、全书基石、第一卷经过，以及第二至六卷每卷一页（2026-11-23 按编辑审读意见校准）；此前后五卷的详细展开移入[全书素材：第二至六卷](全书素材_第二至六卷.md)，只作回收素材。
- 世界历史与信仰：[世界通史](novel_assistant/knowledge_base/wiki/events/world_history.md)、[旧神与邪神信仰辨析](novel_assistant/knowledge_base/wiki/world/mechanisms/old_gods_and_corrupt_worship.md)、[矮人诸国与迁居群体](novel_assistant/knowledge_base/wiki/factions/dwarven_realms.md)。
- 当前世界地图：[受控底稿v3](设定集/地图/世界地图_受控底稿_v3/README.md)、[世界地理正本](novel_assistant/knowledge_base/wiki/locations/world_geography.md)。
- 东境地理与沿革：[地理与地名](novel_assistant/knowledge_base/wiki/locations/eastern_geography.md)、[形成史](novel_assistant/knowledge_base/wiki/events/eastern_march_formation.md)。
- 当前东境地图：[羊皮纸地图 v5](设定集/地图/东境_羊皮纸地图_v5.png)、[地图入口与版本说明](设定集/地图/README.md)、[领地／教区／沿革示意图](设定集/地图/东境_领地教区与沿革示意.html)。
- 世界地图：[羊皮纸表现图](设定集/地图/世界_羊皮纸地图_v1.png)、[已采用的空间底稿v3](设定集/地图/世界地图_受控底稿_v3/README.md)。
- 当前设定：[东境政治总案](novel_assistant/knowledge_base/wiki/world/mechanisms/imperial_pressure_on_east.md)、[战后秩序与监护争端](novel_assistant/knowledge_base/wiki/events/eastern_political_settlement.md)。
- [第一卷工作区状态](第一卷/README.md)：2026-11-23已随全书 L0–L3 校准同步：废除旧《故事集》体系，药剂回归正文口径定为**四支金色药水救急倒计时**，北上伏击改凭无阵封闭以太回路（管壁外零以太逸散、顺自然温差导流）低阶法术突围，醇谷婚礼战争改为首次主动撑开静默截断式“立界”护人破局并促使文明权柄正式成熟成型（外来药剂从此退场）、初次敲松封印；圣阿芒和平商议、粮运接西方港口与乌尔赞自主战争保留，同日按编辑审读意见校准：米凯莱死于尤利安在剧团夜战中的迟疑，西尔维娅扣下笔记本作担保，封闭回路的异常靠缺席显出；具体细纲留待下一轮细化。旧细纲与旧行动线仍为历史材料。

## 权威边界

- Wiki 与确认后的结构化知识卡是长期正本。
- `第一卷/大纲.md` 与 `第二卷/大纲.md` 分别保存对应卷已确认或明确标注状态的卷级剧情节点。
- `第一卷/细纲/` 内经作者确认后建立的文件是章节执行工作稿，其状态以 `第一卷/README.md` 为准。
- `第一卷/素材池.md` 提供素材；大纲的效力另算。
- `设定集/` 的四个分册是可重建阅读视图；`地图/` 中经确认的图稿另行保存，由地理 Wiki 绑定，作为文字正本的视觉参考。
- `归档/` 内容全部失去活动版本效力。

重建知识派生层：

```bash
python3 novel_assistant/tools/novel_assistant/rebuild_all.py
python3 novel_assistant/tools/novel_assistant/wiki_projection.py export-all
```
