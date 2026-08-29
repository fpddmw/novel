from __future__ import annotations

import sys
import tempfile
import unittest
import json
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[3]
TOOLS = ROOT / "novel_assistant/tools/novel_assistant"
sys.path.insert(0, str(TOOLS))

import agent_memory  # noqa: E402
import build_canon_relations  # noqa: E402
import build_story_graph  # noqa: E402
import canon_sync  # noqa: E402
import tool_utils  # noqa: E402


class ToolMechanismTests(unittest.TestCase):
    def test_path_boundary_rejects_prefix_siblings(self) -> None:
        wiki_root = ROOT / "novel_assistant/knowledge_base/wiki"
        evil_wiki_sibling = ROOT / "novel_assistant/knowledge_base/wiki_evil/page.md"
        with self.assertRaises(ValueError):
            tool_utils.ensure_under(evil_wiki_sibling, wiki_root, "wiki test")

        with self.assertRaises(ValueError):
            canon_sync.resolve_kb_path("novel_assistant/knowledge_base_evil/entities.json")

        with self.assertRaises(ValueError):
            agent_memory.memory_root({"agent_memory_root": "novel_assistant/knowledge_base_evil/meta"})

    def test_source_fingerprint_detects_content_changes(self) -> None:
        reports_root = ROOT / "novel_assistant/reports"
        reports_root.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=reports_root) as temp_dir:
            path = Path(temp_dir) / "fingerprint.md"
            path.write_text("first", encoding="utf-8")
            first = tool_utils.source_fingerprint([path])
            path.write_text("second", encoding="utf-8")
            second = tool_utils.source_fingerprint([path])

        self.assertFalse(tool_utils.fingerprint_matches(first, second))

    def test_cache_freshness_requires_tool_fingerprint_when_requested(self) -> None:
        source_fp = tool_utils.source_fingerprint([ROOT / "novel_assistant/tools/novel_assistant/config.json"])
        cache_without_tool = {"source_fingerprint": source_fp}
        self.assertFalse(
            tool_utils.cache_is_fresh(
                cache_without_tool,
                [ROOT / "novel_assistant/tools/novel_assistant/config.json"],
                tool_paths=[ROOT / "novel_assistant/tools/novel_assistant/tool_utils.py"],
            )
        )

    def test_chapter_plan_records_are_capped_by_planning_source(self) -> None:
        chapter_path = ROOT / "novel_assistant/knowledge_base/chapter_plans/volume_01.json"
        original_load_json = build_canon_relations.load_json
        fixture = {
            "volume": "第一卷",
            "chapters": [
                {
                    "number": 1,
                    "title": "测试章",
                    "status": "current_draft",
                    "function": "测试章节功能",
                    "hook": "测试钩子",
                    "location": "测试地点",
                }
            ],
        }

        def load_fixture(path: Path):
            return fixture if path == chapter_path else original_load_json(path)

        with mock.patch.object(build_canon_relations, "load_json", side_effect=load_fixture):
            built = build_canon_relations.build()
        chapter_plan_path = "novel_assistant/knowledge_base/chapter_plans/volume_01.json"
        hit = next(
            item
            for item in built["assertions"]
            if item["source_path"] == chapter_plan_path and item["source_field"] == "chapters[0].function"
        )

        self.assertEqual(hit["canon_status"], "planned")
        self.assertEqual(hit["canon_layer"], "plot_planning")
        self.assertEqual(hit["source_status_adjustment"]["from_status"], "current_draft")
        self.assertEqual(hit["source_status_adjustment"]["from_layer"], "draft_continuity")
        self.assertEqual(hit["source_status_adjustment"]["to_status"], "planned")
        self.assertEqual(hit["source_status_adjustment"]["to_layer"], "plot_planning")

    def test_chapter_plan_source_fields_use_array_indices(self) -> None:
        chapter_path = ROOT / "novel_assistant/knowledge_base/chapter_plans/volume_01.json"
        original_load_json = build_canon_relations.load_json
        fixture = {
            "volume": "第一卷",
            "chapters": [
                {"number": 1, "title": "第一章", "function": "功能一", "hook": "钩子一"},
                {"number": 2, "title": "第二章", "function": "功能二", "hook": "钩子二"},
            ],
        }

        def load_fixture(path: Path):
            return fixture if path == chapter_path else original_load_json(path)

        with mock.patch.object(build_canon_relations, "load_json", side_effect=load_fixture):
            built = build_canon_relations.build()
        chapter_plan_path = "novel_assistant/knowledge_base/chapter_plans/volume_01.json"
        fields_for_chapter_two = {
            item["source_field"]
            for item in built["assertions"]
            if item["source_path"] == chapter_plan_path and item.get("scope", {}).get("chapter") == 2
        }

        self.assertIn("chapters[1].function", fields_for_chapter_two)
        self.assertIn("chapters[1].hook", fields_for_chapter_two)
        self.assertNotIn("chapters[2].function", fields_for_chapter_two)

    def test_story_graph_node_primary_authority_stays_with_primary_source(self) -> None:
        chapter_path = ROOT / "novel_assistant/knowledge_base/chapter_plans/volume_01.json"
        original_load_json = build_story_graph.load_json
        fixture = {
            "volume": "第一卷",
            "chapters": [
                {
                    "number": 1,
                    "title": "测试章",
                    "status": "current_draft",
                    "function": "测试章节功能",
                    "hook": "测试钩子",
                    "location": "测试地点",
                }
            ],
        }

        def load_fixture(path: Path):
            return fixture if path == chapter_path else original_load_json(path)

        with mock.patch.object(build_story_graph, "load_json", side_effect=load_fixture):
            build_story_graph.build()
        nodes_path = ROOT / "novel_assistant/retrieval/index/story_graph_nodes.jsonl"
        chapter_one = next(
            item
            for item in (
                json.loads(line)
                for line in nodes_path.read_text(encoding="utf-8-sig").splitlines()
                if line.strip()
            )
            if item.get("id") == "chapter_1"
        )

        self.assertEqual(chapter_one["source_path"], "novel_assistant/knowledge_base/chapter_plans/volume_01.json")
        self.assertEqual(chapter_one["canon_status"], "planned")
        self.assertEqual(chapter_one["canon_layer"], "plot_planning")
        self.assertEqual(chapter_one["source_authority"], "derived_candidate")
        self.assertIn("best_source_authority", chapter_one)
        self.assertEqual(chapter_one["source_status_adjustment"]["from_status"], "current_draft")

    def test_manuscript_object_candidate_filter_is_contextual(self) -> None:
        carried = build_story_graph.normalize_object_label("手里拎着一只邮袋")
        self.assertEqual(carried, "邮袋")
        self.assertTrue(build_story_graph.object_label_is_valid(carried))

        low_signal = build_story_graph.normalize_object_label("又从衣袋")
        self.assertEqual(low_signal, "衣袋")
        self.assertFalse(build_story_graph.object_label_is_valid(low_signal))

        line = "它看上去像一只木箱"
        raw = "一只木箱"
        start = line.index(raw)
        label = build_story_graph.normalize_object_label(raw)
        self.assertFalse(build_story_graph.object_match_is_informative(line, start, start + len(raw), label))


if __name__ == "__main__":
    unittest.main()
