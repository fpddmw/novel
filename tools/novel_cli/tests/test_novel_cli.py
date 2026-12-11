from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
import sys

TOOLS_DIR = Path(__file__).resolve().parents[2]
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from novel_cli import check, compile as compile_mod, export, refs, search, store


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class NovelCliTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        write_text(
            self.root / "wiki/characters/hero.md",
            """---
id: char_hero
title: 主角甲
kind: character
status: stable
scope: series
aliases: [甲君, 阿甲]
links: [loc_town]
updated: 2026-12-01
---
# 主角甲

住在 [[loc_town|石桥镇]]，使用抑制药剂维持稳态。
""",
        )
        write_text(
            self.root / "wiki/locations/town.md",
            """---
id: loc_town
title: 石桥镇
kind: location
status: stable
scope: volume_01
aliases: [施泰因布鲁克]
links: [char_hero]
updated: 2026-12-01
---
# 石桥镇

边地小镇，详情见 [总纲](../../新版大纲.md)。
""",
        )
        write_text(
            self.root / "wiki/world/objects/potion.md",
            """---
id: obj_potion
title: 抑制药剂
kind: object
status: stable
scope: volume_01
aliases: [药剂]
links: [char_hero]
updated: 2026-12-01
---
# 抑制药剂

淡金色微凉药液。

待确认方案：此处不该出现在设定集阅读版中。
""",
        )
        write_text(
            self.root / "wiki/events/draft_idea.md",
            """---
id: event_pending
title: 未定事件
kind: event
status: pending_confirmation
scope: volume_01
aliases: []
links: [char_hero]
updated: 2026-12-01
---
# 未定事件

不应导出。
""",
        )
        write_text(self.root / "新版大纲.md", "# 总纲\n\n石桥镇开篇与抑制药剂。\n")
        write_text(self.root / "第一卷/正文/01_第一章.md", "# 第一章\n\n主角甲在石桥镇醒来。\n")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_check_passes_clean_fixture_and_catches_errors(self) -> None:
        export.export_all(root=self.root)
        res = check.check_workspace(root=self.root, check_export=True)
        self.assertTrue(res["ok"], res)
        self.assertEqual(res["stats"]["wiki_pages"], 4)

        # Introduce alias collision + broken link
        write_text(
            self.root / "wiki/locations/dup.md",
            """---
id: loc_dup
title: 重复地名
kind: location
status: stable
scope: volume_01
aliases: [石桥镇]
links: [missing_id]
updated: 2026-12-01
---
# 重复地名

链接 [坏链](../不存在.md)。
""",
        )
        bad = check.check_workspace(root=self.root, check_export=True)
        self.assertFalse(bad["ok"])
        self.assertEqual(bad["stats"]["alias_collisions"], 1)
        self.assertEqual(bad["stats"]["broken_wikilinks"], 1)
        self.assertEqual(bad["stats"]["broken_relative_links"], 1)
        self.assertTrue(bad["export_stale"])

    def test_export_filters_pending_and_redacts_candidate_paragraphs(self) -> None:
        res1 = export.export_all(root=self.root)
        self.assertIn("character_index", res1["written"])
        world_doc = (self.root / "设定集/02_世界规则与物件.md").read_text(encoding="utf-8")
        events_doc = (self.root / "设定集/04_剧情线与事件.md").read_text(encoding="utf-8")
        self.assertIn("淡金色微凉药液", world_doc)
        self.assertNotIn("待确认方案：此处不该出现在设定集阅读版中", world_doc)
        self.assertIn("阅读版暂不收录", world_doc)
        self.assertNotIn("未定事件", events_doc)

        # Second check should report unchanged and zero stale
        res2 = export.export_all(root=self.root, check=True)
        self.assertEqual(res2["stale"], {})
        self.assertEqual(len(res2["unchanged"]), 4)

    def test_search_cjk_and_hop_expansion(self) -> None:
        res = search.search_docs("抑制药剂", root=self.root, hops=1)
        ids = [item["id"] for item in res["results"]]
        self.assertIn("obj_potion", ids)
        self.assertIn("char_hero", ids)
        self.assertTrue(any(item["path"] == "新版大纲.md" for item in res["results"]))

    def test_refs_rename_and_touch(self) -> None:
        found = refs.find_refs("loc_town", root=self.root)
        self.assertIn("wiki/characters/hero.md", found["frontmatter_links"])
        self.assertEqual(len(found["wikilinks"]), 1)

        preview = refs.rename_id("loc_town", "loc_steinbruck", root=self.root, dry_run=True)
        self.assertEqual(len(preview["changed_files"]), 2)
        refs.rename_id("loc_town", "loc_steinbruck", root=self.root, dry_run=False)
        hero_text = (self.root / "wiki/characters/hero.md").read_text(encoding="utf-8")
        self.assertIn("[[loc_steinbruck|石桥镇]]", hero_text)
        self.assertIn("links: [loc_steinbruck]", hero_text)

        touched = refs.touch_pages(["wiki/characters/hero.md"], root=self.root, today="2026-12-11")
        self.assertIn("wiki/characters/hero.md", touched["changed_files"])
        self.assertIn("updated: 2026-12-11", (self.root / "wiki/characters/hero.md").read_text(encoding="utf-8"))

    def test_compile_volume(self) -> None:
        res = compile_mod.compile_volume(volume=1, root=self.root)
        self.assertEqual(res["chapter_count"], 1)
        self.assertGreater(res["total_chars"], 5)
        self.assertTrue((self.root / res["outputs"]["compiled"]).exists())


if __name__ == "__main__":
    unittest.main()
