from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "novel_assistant/tools/novel_assistant"))
import wiki_projection as projection


def page(page_id="approved", kind="character", status="stable", text="# 人物\n\n已确认事实。"):
    return {
        "id": page_id, "title": page_id, "kind": kind, "status": status,
        "scope": "series", "path": f"wiki/characters/{page_id}.md", "text": text,
    }


class WikiProjectionTests(unittest.TestCase):
    def test_secret_objects_are_exported_and_unconfirmed_pages_are_excluded(self):
        pages = [page("ashes", "secret_object"), page("adopted", status="planned")]
        pages += [page(status, status=status) for status in projection.PROJECTION_EXCLUDED_STATUSES]
        documents = projection.projection_documents({}, {"pages": pages})
        self.assertIn("- id: `ashes`", documents["world_reference"])
        self.assertIn("- id: `adopted`", documents["character_index"])
        joined = "\n".join(documents.values())
        for status in projection.PROJECTION_EXCLUDED_STATUSES:
            self.assertNotIn(f"- id: `{status}`", joined)

    def test_unknown_kind_or_status_stops_export(self):
        for item in [page(kind="unmapped_kind"), page(status="unknown_status")]:
            with self.subTest(item=item), self.assertRaises(ValueError):
                projection.projection_documents({}, {"pages": [item]})

    def test_parse_errors_stop_export(self):
        with self.assertRaisesRegex(ValueError, "missing frontmatter"):
            projection.projection_documents({}, {"pages": [], "errors": ["missing frontmatter"]})

    def test_explicit_candidates_are_omitted_only_in_reading_projection(self):
        body = "# 人物\n\n已确认事实。\n\n假名属于待确认方案。\n\n已采用的未来行动〔planned〕。"
        item = page(text=body)
        rendered = "\n".join(projection.page_line(
            item, include_sections=True, output_path=ROOT / "设定集/01_人物.md",
        ))
        self.assertIn("已确认事实。", rendered)
        self.assertIn("已采用的未来行动〔planned〕。", rendered)
        self.assertIn(projection.UNCONFIRMED_NOTICE, rendered)
        self.assertNotIn("假名", rendered)
        self.assertEqual(item["text"], body)
        self.assertIn("假名", "\n".join(projection.page_line(item, include_sections=True)))

    def test_relative_links_images_anchors_titles_and_external_links(self):
        source = ROOT / "wiki/characters/hero.md"
        output = ROOT / "设定集/01_人物.md"
        text = (
            '[同伴](ally.md#经历) ![图](../map.png) '
            '[标题](<../with spaces.md> "说明") '
            '[段落](#经历) [网站](https://example.com/a#b) [邮件](mailto:a@example.com)'
        )
        rendered = projection.rewrite_relative_links(text, source, output)
        self.assertIn('[同伴](<../wiki/characters/ally.md#经历>)', rendered)
        self.assertIn('![图](<../wiki/map.png>)', rendered)
        self.assertIn('[标题](<../wiki/with spaces.md> "说明")', rendered)
        self.assertIn('[段落](<../wiki/characters/hero.md#经历>)', rendered)
        self.assertIn('[网站](<https://example.com/a#b>)', rendered)
        self.assertIn('[邮件](<mailto:a@example.com>)', rendered)

    def test_markdown_examples_in_code_are_unchanged(self):
        source = ROOT / "wiki/hero.md"
        output = ROOT / "设定集/01_人物.md"
        text = '`[example](relative.md)`\n\n```markdown\n[example](relative.md)\n```'
        self.assertEqual(projection.rewrite_relative_links(text, source, output), text)

    def test_check_is_read_only_and_repeat_export_preserves_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            wiki = {"pages": [page()]}
            with mock.patch.object(projection, "ROOT", root), mock.patch.object(
                projection, "load_json", return_value={},
            ):
                before = projection.export_all(wiki=wiki, check=True)
                self.assertEqual(len(before["stale"]), 4)
                self.assertEqual(list(root.iterdir()), [])
                first = projection.export_all(wiki=wiki)
                self.assertEqual(len(first["written"]), 4)
                paths = [root / name for name in first["written"].values()]
                snapshot = {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in paths}
                second = projection.export_all(wiki=wiki)
                self.assertEqual(len(second["unchanged"]), 4)
                self.assertFalse(projection.export_all(wiki=wiki, check=True)["stale"])
                wiki["pages"][0]["text"] += "\n\n已确认的新增内容。"
                self.assertEqual(len(projection.export_all(wiki=wiki, check=True)["stale"]), 1)
                for path in paths:
                    self.assertEqual((path.read_bytes(), path.stat().st_mtime_ns), snapshot[path])
                self.assertEqual(len(projection.export_all(wiki=wiki)["written"]), 1)


if __name__ == "__main__":
    unittest.main()
