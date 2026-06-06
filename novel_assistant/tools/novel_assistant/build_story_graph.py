from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

import tool_utils


ROOT = tool_utils.ROOT
CONFIG_PATH = tool_utils.CONFIG_PATH

DEFAULT_NODES_OUTPUT = "novel_assistant/retrieval/index/story_graph_nodes.jsonl"
DEFAULT_EDGES_OUTPUT = "novel_assistant/retrieval/index/story_graph_edges.jsonl"
DEFAULT_CANDIDATES_OUTPUT = "novel_assistant/retrieval/index/manuscript_relation_candidates.jsonl"

NODE_TYPES = {
    "character",
    "location",
    "faction",
    "object",
    "practice",
    "social_role",
    "term",
    "chapter",
    "event",
}

EDGE_TYPES = {
    "appears_in_chapter",
    "located_at",
    "met_or_interacted_with",
    "works_at",
    "member_of",
    "family_or_household_of",
    "delivered_to",
    "owns_or_holds",
    "depends_on",
    "threatens",
    "knows",
    "does_not_know",
    "misreads",
    "publicly_observed",
    "rumored_about",
    "uses_practice",
    "constrained_by",
    "source_mentions",
}

GROUP_NODE_TYPE = {
    "characters": "character",
    "factions": "faction",
    "locations": "location",
    "terms": "term",
}

CATEGORY_NODE_TYPE = {
    "artifact": "object",
    "institution": "faction",
    "location": "location",
    "object": "object",
    "plot_device": "event",
    "practice": "practice",
    "ritual": "practice",
    "secret": "term",
    "symbol": "object",
    "term": "term",
}

WIKI_KIND_NODE_TYPE = {
    "character": "character",
    "person": "character",
    "location": "location",
    "place": "location",
    "faction": "faction",
    "institution": "faction",
    "object": "object",
    "artifact": "object",
    "practice": "practice",
    "social_role": "social_role",
    "custom": "practice",
    "mechanism": "term",
    "world_rule": "term",
    "world_reference": "term",
    "term": "term",
    "concept": "term",
    "plot_thread": "event",
    "thread": "event",
    "event": "event",
}

WIKI_KIND_CANON_LAYER = {
    "character": "character_baseline",
    "person": "character_baseline",
    "location": "hard_setting",
    "place": "hard_setting",
    "faction": "faction_definition",
    "institution": "faction_definition",
    "object": "terminology",
    "artifact": "terminology",
    "practice": "hard_setting",
    "social_role": "hard_setting",
    "custom": "hard_setting",
    "mechanism": "hard_setting",
    "world_rule": "hard_setting",
    "world_reference": "historical_reference",
    "term": "terminology",
    "concept": "terminology",
    "plot_thread": "draft_continuity",
    "thread": "draft_continuity",
    "event": "draft_continuity",
}

WIKI_NON_STORY_KINDS = {
    "agent_memory",
    "author_preference",
    "guide",
    "methodology",
    "process_rule",
}

CURRENT_DRAFT_STATUSES = {"draft", "正文已写", "正文工作稿", "背景正本", "seeded", "partially_paid", "paid"}
OUTLINE_STATUSES = {"outline_draft", "细纲草稿", "细纲与关键段落草稿", "draft_outline"}
PLANNED_STATUSES = {"planned", "规划", "占位稿"}

SOURCE_AUTHORITY_ORDER = {
    "hard_canon": 0,
    "accepted_manuscript": 1,
    "working_draft": 2,
    "derived_candidate": 3,
    "reference": 4,
    "superseded": 9,
}

MANUSCRIPT_STATE_TO_AUTHORITY = {
    "accepted_manuscript": "accepted_manuscript",
    "working_draft": "working_draft",
    "planning_material": "derived_candidate",
    "superseded": "superseded",
}

MANUSCRIPT_STATE_TO_STATUS = {
    "accepted_manuscript": "current_draft",
    "working_draft": "current_draft",
    "planning_material": "planned",
    "superseded": "deprecated",
}

MANUSCRIPT_STATE_TO_CONFIDENCE = {
    "accepted_manuscript": 0.74,
    "working_draft": 0.56,
    "planning_material": 0.42,
    "superseded": 0.1,
}

MANUSCRIPT_STATUS_REGISTRY = "novel_assistant/knowledge_base/manuscript_status.json"

CHINESE_DIGITS = {
    "零": 0,
    "一": 1,
    "二": 2,
    "两": 2,
    "三": 3,
    "四": 4,
    "五": 5,
    "六": 6,
    "七": 7,
    "八": 8,
    "九": 9,
}

INT_TO_CHINESE = {
    1: "一",
    2: "二",
    3: "三",
    4: "四",
    5: "五",
    6: "六",
    7: "七",
    8: "八",
    9: "九",
    10: "十",
    11: "十一",
    12: "十二",
}


def load_json(path: Path) -> Any:
    return tool_utils.load_json(path)


def rel(path: Path) -> str:
    return tool_utils.rel(path)


def normalize_path(value: str) -> str:
    return tool_utils.normalize_path(value)


def graph_source_files(config: dict[str, Any]) -> list[Path]:
    return tool_utils.iter_config_source_files(config)


def load_source_registry() -> dict[str, dict[str, Any]]:
    path = ROOT / "novel_assistant/knowledge_base/sources.json"
    if not path.exists():
        return {}
    data = load_json(path)
    registry: dict[str, dict[str, Any]] = {}
    for section in ("canonical_sources", "knowledge_cards"):
        for item in data.get(section, []):
            if not isinstance(item, dict):
                continue
            source_path = normalize_path(item.get("path", ""))
            if not source_path:
                continue
            registry[source_path] = {
                "registry_section": section,
                "type": item.get("type"),
                "trust": item.get("trust"),
                "canon_layer": item.get("canon_layer"),
                "canon_status": item.get("canon_status"),
                "index_policy": item.get("index_policy"),
                "record_status_policy": item.get("record_status_policy"),
            }
    return registry


def stable_hash(*parts: Any) -> str:
    raw = "\u241f".join(str(part) for part in parts).encode("utf-8")
    return hashlib.sha1(raw).hexdigest()[:16]


def file_updated_at(path: Path) -> str:
    return datetime.fromtimestamp(path.stat().st_mtime).isoformat(timespec="seconds")


def canon_status(value: str | None, default: str = "stable") -> str:
    if not value:
        return default
    normalized = value.strip()
    if normalized in {"stable", "confirmed", "正本", "硬设定"}:
        return "stable"
    if normalized == "current_draft" or normalized in CURRENT_DRAFT_STATUSES:
        return "current_draft"
    if normalized == "outline_draft" or normalized in OUTLINE_STATUSES:
        return "outline_draft"
    if normalized in PLANNED_STATUSES:
        return "planned"
    if normalized in {"reference", "style_reference"}:
        return "reference"
    if normalized in {"pending", "待确认", "pending_confirmation"}:
        return "pending_confirmation"
    if normalized in {"temporary", "临时"}:
        return "temporary"
    if normalized == "deprecated":
        return "deprecated"
    return default


def infer_source_authority(canon_layer: str, status: str, node_status: str = "confirmed") -> str:
    if status == "deprecated":
        return "superseded"
    if status == "reference" or canon_layer == "style_reference":
        return "reference"
    if node_status == "derived" or status in {"planned", "outline_draft", "pending_confirmation", "temporary"}:
        return "derived_candidate"
    if status == "stable" and canon_layer in {
        "hard_setting",
        "character_baseline",
        "faction_definition",
        "terminology",
        "canon_governance",
    }:
        return "hard_canon"
    if status == "current_draft" and canon_layer in {"draft_continuity", "knowledge_boundary", "information_boundary"}:
        return "working_draft"
    if status == "stable":
        return "hard_canon"
    return "derived_candidate"


def better_authority(left: str | None, right: str | None) -> str:
    left = left or "derived_candidate"
    right = right or "derived_candidate"
    if SOURCE_AUTHORITY_ORDER.get(right, 99) < SOURCE_AUTHORITY_ORDER.get(left, 99):
        return right
    return left


def layer_for_status(status: str, current_layer: str = "draft_continuity") -> str:
    if status in {"planned", "outline_draft"}:
        return "plot_planning"
    return current_layer


def volume_state_status(key: str, value: Any) -> str:
    if isinstance(value, dict):
        explicit_status = value.get("status") or value.get("canon_status")
        if explicit_status:
            return canon_status(str(explicit_status), "current_draft")

    key_lower = key.lower()
    if key_lower in {
        "chapter_05",
        "chapter_06",
        "chapter_07",
        "chapter_08",
        "chapter_09",
        "chapter_10",
        "chapter_11",
        "after_attack",
        "after_mellowvale_bride",
        "future_arc",
        "later_arc",
        "pressure",
        "end",
        "arc_boundary",
        "relationship_start",
    }:
        return "planned"

    text = f"{key} {value}"
    if any(token in text for token in ("第五章", "第六章", "第七章", "第八章", "第九章", "第十章", "第十一章", "后续", "later", "future")):
        return "planned"
    if any(token in text for token in ("细纲", "outline")):
        return "outline_draft"
    return "current_draft"


def safe_excerpt(value: Any, limit: int = 220) -> str:
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        text = json.dumps(value, ensure_ascii=False, sort_keys=True)
    else:
        text = str(value)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def clean_name(value: Any) -> str:
    text = safe_excerpt(value, 80)
    text = text.strip(" \t\r\n,，、。！？?；;：:\"“”'‘’[]【】")
    return re.sub(r"\s+", " ", text)


def compact_label(value: Any, limit: int = 42) -> str:
    text = clean_name(value)
    text = re.split(r"[。；;]", text, maxsplit=1)[0]
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def chinese_number(value: str) -> int | None:
    if value.isdigit():
        return int(value)
    if value == "十":
        return 10
    if value.startswith("十"):
        tail = value[1:]
        return 10 + CHINESE_DIGITS.get(tail, 0)
    if "十" in value:
        head, tail = value.split("十", 1)
        base = CHINESE_DIGITS.get(head, 0) * 10
        return base + CHINESE_DIGITS.get(tail, 0)
    if value in CHINESE_DIGITS:
        return CHINESE_DIGITS[value]
    return None


def extract_chapter_numbers(value: Any) -> list[int]:
    text = safe_excerpt(value, 300)
    numbers: set[int] = set()

    for match in re.finditer(r"第([一二两三四五六七八九十\d]+)\s*(?:至|到|-)\s*([一二两三四五六七八九十\d]+)章", text):
        start = chinese_number(match.group(1))
        end = chinese_number(match.group(2))
        if start is not None and end is not None and 0 < start <= end <= 40:
            numbers.update(range(start, end + 1))

    for match in re.finditer(r"第([一二两三四五六七八九十\d]+)章", text):
        number = chinese_number(match.group(1))
        if number is not None and 0 < number <= 40:
            numbers.add(number)

    for match in re.finditer(r"(?<!\d)(\d{1,2})\s*-\s*(\d{1,2})(?!\d)", text):
        start = int(match.group(1))
        end = int(match.group(2))
        if 0 < start <= end <= 40:
            numbers.update(range(start, end + 1))

    if isinstance(value, int):
        numbers.add(value)
    elif isinstance(value, str) and value.strip().isdigit():
        numbers.add(int(value.strip()))

    return sorted(numbers)


def source_ref_chapter_numbers(source_refs: list[Any]) -> list[int]:
    numbers: set[int] = set()
    for ref in source_refs:
        text = str(ref)
        match = re.search(r"/(\d{2})[_\u005f]", text)
        if match:
            numbers.add(int(match.group(1)))
        numbers.update(extract_chapter_numbers(text))
    return sorted(numbers)


class StoryGraphBuilder:
    def __init__(self, source_registry: dict[str, dict[str, Any]] | None = None) -> None:
        self.nodes: dict[str, dict[str, Any]] = {}
        self.edges: dict[str, dict[str, Any]] = {}
        self.alias_lookup: dict[str, list[str]] = {}
        self.chapter_titles: dict[int, str] = {}
        self.source_registry = source_registry or {}

    def _source_record(
        self,
        *,
        source_path: Path,
        source_field: str,
        canon_layer: str,
        status: str,
        node_status: str,
        confidence: float,
        source_authority: str | None = None,
    ) -> dict[str, Any]:
        source_rel = rel(source_path)
        source_meta = self.source_registry.get(source_rel)
        original_status = status
        original_layer = canon_layer
        status = tool_utils.cap_status_by_source(status, source_meta)
        canon_layer = tool_utils.layer_for_capped_status(canon_layer, status)
        source_authority = source_authority or infer_source_authority(canon_layer, status, node_status)
        record = {
            "source_path": source_rel,
            "source_field": source_field,
            "canon_layer": canon_layer,
            "canon_status": status,
            "node_status": node_status,
            "source_authority": source_authority,
            "confidence": confidence,
        }
        if source_meta:
            record["source_metadata"] = source_meta
        if status != original_status or canon_layer != original_layer:
            record["source_status_adjustment"] = {
                "from_status": original_status,
                "from_layer": original_layer,
                "to_status": status,
                "to_layer": canon_layer,
                "reason": "source_metadata_caps_strong_record_status",
            }
        return record

    def _register_alias(self, alias: str, node_id: str) -> None:
        alias = clean_name(alias)
        if not alias:
            return
        values = self.alias_lookup.setdefault(alias, [])
        if node_id not in values:
            values.append(node_id)

    def add_node(
        self,
        *,
        node_id: str,
        name: str,
        node_type: str,
        source_path: Path,
        source_field: str,
        canon_layer: str,
        status: str,
        node_status: str,
        confidence: float,
        aliases: list[str] | None = None,
        tags: list[str] | None = None,
        source_excerpt: str | None = None,
        derived_from: str = "structured_json",
        needs_confirmation: bool | None = None,
        source_authority: str | None = None,
    ) -> dict[str, Any]:
        name = clean_name(name)
        if not name:
            raise ValueError("story graph node requires a name")
        if node_type not in NODE_TYPES:
            node_type = "term"
        aliases = [clean_name(alias) for alias in (aliases or []) if clean_name(alias)]
        tags = [str(tag) for tag in (tags or []) if str(tag)]
        source = self._source_record(
            source_path=source_path,
            source_field=source_field,
            canon_layer=canon_layer,
            status=status,
            node_status=node_status,
            confidence=confidence,
            source_authority=source_authority,
        )
        canon_layer = source["canon_layer"]
        status = source["canon_status"]
        source_authority = source["source_authority"]

        if node_id in self.nodes:
            node = self.nodes[node_id]
            replace_primary = confidence > float(node.get("confidence", 0)) or (
                node.get("node_status") == "derived" and node_status == "confirmed"
            )
            if replace_primary:
                node["name"] = name
                node["type"] = node_type
                node["canon_layer"] = canon_layer
                node["canon_status"] = status
                node["source_authority"] = source_authority
                node["best_source_authority"] = better_authority(
                    node.get("best_source_authority", node.get("source_authority")),
                    source_authority,
                )
                node["source_path"] = rel(source_path)
                node["source_field"] = source_field
                node["source_excerpt"] = safe_excerpt(source_excerpt) if source_excerpt else node.get("source_excerpt", "")
                node["derived_from"] = derived_from
                node["updated_at"] = file_updated_at(source_path)
                if "source_metadata" in source:
                    node["source_metadata"] = source["source_metadata"]
                else:
                    node.pop("source_metadata", None)
                if "source_status_adjustment" in source:
                    node["source_status_adjustment"] = source["source_status_adjustment"]
                else:
                    node.pop("source_status_adjustment", None)
            else:
                node["best_source_authority"] = better_authority(
                    node.get("best_source_authority", node.get("source_authority")),
                    source_authority,
                )
            node["aliases"] = sorted(set(node.get("aliases", []) + aliases))
            node["tags"] = sorted(set(node.get("tags", []) + tags))
            node.setdefault("sources", [])
            if source not in node["sources"]:
                node["sources"].append(source)
            if node.get("node_status") == "derived" and node_status == "confirmed":
                node["node_status"] = "confirmed"
                node["confidence"] = max(float(node.get("confidence", 0)), confidence)
                node["needs_confirmation"] = False
            elif confidence > float(node.get("confidence", 0)):
                node["confidence"] = confidence
            if node_status == "confirmed" and node.get("needs_confirmation") is True:
                node["needs_confirmation"] = False
            if source_excerpt and not node.get("source_excerpt"):
                node["source_excerpt"] = safe_excerpt(source_excerpt)
        else:
            node = {
                "id": node_id,
                "name": name,
                "type": node_type,
                "aliases": sorted(set(aliases)),
                "tags": sorted(set(tags)),
                "canon_layer": canon_layer,
                "canon_status": status,
                "source_authority": source_authority,
                "best_source_authority": source_authority,
                "node_status": node_status,
                "confidence": confidence,
                "source_path": rel(source_path),
                "source_field": source_field,
                "source_excerpt": safe_excerpt(source_excerpt) if source_excerpt else "",
                "derived_from": derived_from,
                "updated_at": file_updated_at(source_path),
                "sources": [source],
            }
            if "source_metadata" in source:
                node["source_metadata"] = source["source_metadata"]
            if "source_status_adjustment" in source:
                node["source_status_adjustment"] = source["source_status_adjustment"]
            if needs_confirmation is not None:
                node["needs_confirmation"] = needs_confirmation
            elif node_status == "derived":
                node["needs_confirmation"] = True
            self.nodes[node_id] = node

        self._register_alias(name, node_id)
        for alias in aliases:
            self._register_alias(alias, node_id)
        return self.nodes[node_id]

    def find_node_ids(self, name: str) -> list[str]:
        name = clean_name(name)
        if not name:
            return []
        direct = self.alias_lookup.get(name)
        if direct:
            return direct
        for separator in ("（", "(", "：", ":"):
            if separator in name:
                direct = self.alias_lookup.get(clean_name(name.split(separator, 1)[0]))
                if direct:
                    return direct
        return []

    def add_aliases(self, node_id: str, aliases: list[str], tags: list[str] | None = None) -> None:
        if node_id not in self.nodes:
            return
        node = self.nodes[node_id]
        clean_aliases = [clean_name(alias) for alias in aliases if clean_name(alias)]
        node["aliases"] = sorted(set(node.get("aliases", []) + clean_aliases))
        if tags:
            node["tags"] = sorted(set(node.get("tags", []) + [tag for tag in tags if tag]))
        for alias in clean_aliases:
            self._register_alias(alias, node_id)

    def ensure_named_node(
        self,
        name: str,
        *,
        node_type_hint: str,
        source_path: Path,
        source_field: str,
        canon_layer: str,
        status: str,
        confidence: float = 0.62,
        derived_from: str = "structured_json.derived_name",
        aliases: list[str] | None = None,
        tags: list[str] | None = None,
        source_authority: str | None = None,
        source_excerpt: str | None = None,
    ) -> dict[str, Any]:
        matches = self.find_node_ids(name)
        if matches:
            if aliases or tags:
                self.add_aliases(matches[0], aliases or [], tags)
            if source_authority:
                node = self.nodes[matches[0]]
                node["best_source_authority"] = better_authority(
                    node.get("best_source_authority", node.get("source_authority")),
                    source_authority,
                )
                source = self._source_record(
                    source_path=source_path,
                    source_field=source_field,
                    canon_layer=canon_layer,
                    status=status,
                    node_status=node.get("node_status", "derived"),
                    confidence=confidence,
                    source_authority=source_authority,
                )
                node.setdefault("sources", [])
                if source not in node["sources"]:
                    node["sources"].append(source)
                if source_excerpt and not node.get("source_excerpt"):
                    node["source_excerpt"] = safe_excerpt(source_excerpt)
            return self.nodes[matches[0]]
        node_type = node_type_hint if node_type_hint in NODE_TYPES else "term"
        node_id = f"derived_{node_type}_{stable_hash(clean_name(name))[:12]}"
        return self.add_node(
            node_id=node_id,
            name=name,
            node_type=node_type,
            source_path=source_path,
            source_field=source_field,
            canon_layer=canon_layer,
            status=status,
            node_status="derived",
            confidence=confidence,
            aliases=aliases,
            tags=sorted(set(["derived"] + (tags or []))),
            source_excerpt=source_excerpt or name,
            derived_from=derived_from,
            needs_confirmation=True,
            source_authority=source_authority,
        )

    def ensure_chapter_node(
        self,
        number: int,
        *,
        title: str | None,
        source_path: Path,
        source_field: str,
        canon_layer: str,
        status: str,
        confidence: float = 0.9,
        node_status: str = "confirmed",
        source_authority: str | None = None,
    ) -> dict[str, Any]:
        if title:
            self.chapter_titles[number] = title
        title = title or self.chapter_titles.get(number) or f"第{number}章"
        return self.add_node(
            node_id=f"chapter_{number}",
            name=title,
            node_type="chapter",
            source_path=source_path,
            source_field=source_field,
            canon_layer=canon_layer,
            status=status,
            node_status=node_status,
            confidence=confidence,
            aliases=[f"第{number}章", f"第{INT_TO_CHINESE.get(number, str(number))}章", title],
            tags=["chapter"],
            source_excerpt=title,
            derived_from="structured_json.chapter_anchor",
            needs_confirmation=False if node_status == "confirmed" else True,
            source_authority=source_authority,
        )

    def add_edge(
        self,
        *,
        subject_id: str,
        predicate: str,
        object_id: str,
        source_path: Path,
        source_field: str,
        canon_layer: str,
        status: str,
        source_excerpt: Any = "",
        chapter: int | str | None = None,
        volume: str | None = None,
        confidence: float = 0.8,
        derived_from: str = "structured_json",
        node_status: str | None = None,
        source_authority: str | None = None,
    ) -> dict[str, Any] | None:
        if subject_id not in self.nodes or object_id not in self.nodes:
            return None
        if predicate not in EDGE_TYPES:
            predicate = "source_mentions"
        subject = self.nodes[subject_id]
        obj = self.nodes[object_id]
        edge_status = node_status or (
            "confirmed"
            if subject.get("node_status") == "confirmed" and obj.get("node_status") == "confirmed"
            else "derived"
        )
        source = self._source_record(
            source_path=source_path,
            source_field=source_field,
            canon_layer=canon_layer,
            status=status,
            node_status=edge_status,
            confidence=confidence,
            source_authority=source_authority,
        )
        canon_layer = source["canon_layer"]
        status = source["canon_status"]
        source_authority = source["source_authority"]
        source_rel = source["source_path"]
        edge_id = "edge_" + stable_hash(subject_id, predicate, object_id, source_rel, source_field, safe_excerpt(source_excerpt))
        if edge_id in self.edges:
            return self.edges[edge_id]
        edge = {
            "id": edge_id,
            "subject": subject_id,
            "subject_name": subject.get("name", subject_id),
            "predicate": predicate,
            "object": object_id,
            "object_name": obj.get("name", object_id),
            "subject_type": subject.get("type", "term"),
            "object_type": obj.get("type", "term"),
            "canon_layer": canon_layer,
            "canon_status": status,
            "source_authority": source_authority,
            "source_path": source_rel,
            "source_field": source_field,
            "source_excerpt": safe_excerpt(source_excerpt),
            "chapter": chapter,
            "volume": volume,
            "confidence": confidence,
            "node_status": edge_status,
            "derived_from": derived_from,
            "updated_at": file_updated_at(source_path),
        }
        if "source_metadata" in source:
            edge["source_metadata"] = source["source_metadata"]
        if "source_status_adjustment" in source:
            edge["source_status_adjustment"] = source["source_status_adjustment"]
        self.edges[edge_id] = edge
        return edge

    def mentioned_nodes(self, text: Any, *, exclude_ids: set[str] | None = None) -> list[dict[str, Any]]:
        excerpt = safe_excerpt(text, 1200)
        exclude_ids = exclude_ids or set()
        hits: list[dict[str, Any]] = []
        seen: set[str] = set()
        for alias in sorted(self.alias_lookup, key=len, reverse=True):
            if len(alias) < 2 or alias not in excerpt:
                continue
            for node_id in self.alias_lookup[alias]:
                if node_id in exclude_ids or node_id in seen:
                    continue
                seen.add(node_id)
                hit = dict(self.nodes[node_id])
                hit["matched_alias"] = alias
                hits.append(hit)
        return hits

    def add_source_mentions(
        self,
        *,
        subject_id: str,
        text: Any,
        source_path: Path,
        source_field: str,
        canon_layer: str,
        status: str,
        chapter: int | str | None = None,
        volume: str | None = None,
        confidence: float = 0.58,
        source_authority: str | None = None,
    ) -> None:
        for target in self.mentioned_nodes(text, exclude_ids={subject_id}):
            self.add_edge(
                subject_id=subject_id,
                predicate="source_mentions",
                object_id=target["id"],
                source_path=source_path,
                source_field=source_field,
                canon_layer=canon_layer,
                status=status,
                source_excerpt=text,
                chapter=chapter,
                volume=volume,
                confidence=confidence,
                derived_from="entity_mention_scan",
                node_status="derived" if target.get("node_status") == "derived" else "confirmed",
                source_authority=source_authority,
            )


def add_chapter_appearances(
    builder: StoryGraphBuilder,
    *,
    subject_id: str,
    text: Any,
    source_path: Path,
    source_field: str,
    canon_layer: str,
    status: str,
    volume: str | None = "第一卷",
    confidence: float = 0.78,
) -> None:
    for number in extract_chapter_numbers(text):
        chapter = builder.ensure_chapter_node(
            number,
            title=None,
            source_path=source_path,
            source_field=source_field,
            canon_layer=layer_for_status(status, canon_layer),
            status=status,
            confidence=0.68,
            node_status="derived",
        )
        builder.add_edge(
            subject_id=subject_id,
            predicate="appears_in_chapter",
            object_id=chapter["id"],
            source_path=source_path,
            source_field=source_field,
            canon_layer=canon_layer,
            status=status,
            source_excerpt=text,
            chapter=number,
            volume=volume,
            confidence=confidence,
            derived_from="structured_json.chapter_reference",
        )


def add_detected_location_edges(
    builder: StoryGraphBuilder,
    *,
    subject_id: str,
    where_text: Any,
    source_path: Path,
    source_field: str,
    canon_layer: str,
    status: str,
    chapter: int | str | None,
    volume: str | None,
) -> None:
    locations = [node for node in builder.mentioned_nodes(where_text, exclude_ids={subject_id}) if node.get("type") == "location"]
    if not locations:
        label = compact_label(where_text)
        if label:
            locations = [
                builder.ensure_named_node(
                    label,
                    node_type_hint="location",
                    source_path=source_path,
                    source_field=source_field,
                    canon_layer=canon_layer,
                    status=status,
                    confidence=0.55,
                    derived_from="structured_json.location_text",
                )
            ]
    for location in locations:
        builder.add_edge(
            subject_id=subject_id,
            predicate="located_at",
            object_id=location["id"],
            source_path=source_path,
            source_field=source_field,
            canon_layer=canon_layer,
            status=status,
            source_excerpt=where_text,
            chapter=chapter,
            volume=volume,
            confidence=0.78 if location.get("node_status") == "confirmed" else 0.58,
            derived_from="structured_json.location_field",
        )


def add_knowledge_edge(
    builder: StoryGraphBuilder,
    *,
    subject_id: str,
    predicate: str,
    statement: str,
    source_path: Path,
    source_field: str,
    canon_layer: str,
    status: str,
    chapter: int | str | None,
    volume: str | None,
) -> None:
    statement = clean_name(statement)
    if not statement:
        return
    node = builder.add_node(
        node_id="knowledge_" + stable_hash(subject_id, predicate, statement, source_field)[:12],
        name=compact_label(statement, 64),
        node_type="event",
        source_path=source_path,
        source_field=source_field,
        canon_layer=canon_layer,
        status=status,
        node_status="derived",
        confidence=0.72,
        aliases=[statement],
        tags=["knowledge_state", predicate],
        source_excerpt=statement,
        derived_from="structured_json.knowledge_statement",
        needs_confirmation=True,
    )
    builder.add_edge(
        subject_id=subject_id,
        predicate=predicate,
        object_id=node["id"],
        source_path=source_path,
        source_field=source_field,
        canon_layer=canon_layer,
        status=status,
        source_excerpt=statement,
        chapter=chapter,
        volume=volume,
        confidence=0.86,
        derived_from="structured_json.knowledge_boundaries",
    )
    builder.add_source_mentions(
        subject_id=node["id"],
        text=statement,
        source_path=source_path,
        source_field=source_field,
        canon_layer=canon_layer,
        status=status,
        chapter=chapter,
        volume=volume,
        confidence=0.58,
    )


def build_entities(builder: StoryGraphBuilder) -> None:
    path = ROOT / "novel_assistant/knowledge_base/entities.json"
    data = load_json(path)
    status = canon_status(data.get("canon_status"), "stable")
    layer = data.get("canon_layer", "terminology")
    for group, node_type in GROUP_NODE_TYPE.items():
        for index, item in enumerate(data.get(group, [])):
            builder.add_node(
                node_id=item.get("id") or f"{node_type}_{stable_hash(item.get('name'), index)[:8]}",
                name=item.get("name", ""),
                node_type=node_type,
                source_path=path,
                source_field=f"{group}[{index}]",
                canon_layer=layer,
                status=status,
                node_status="confirmed",
                confidence=1.0,
                aliases=item.get("aliases", []),
                tags=item.get("tags", []) + [group],
                source_excerpt=item,
                derived_from="entities_json",
                needs_confirmation=False,
            )


def build_character_cards(builder: StoryGraphBuilder) -> None:
    for path in sorted((ROOT / "novel_assistant/knowledge_base/characters").glob("*.json")):
        data = load_json(path)
        subject = builder.add_node(
            node_id=data.get("id") or f"character_{stable_hash(data.get('name'), path.stem)[:8]}",
            name=data.get("name", path.stem),
            node_type="character",
            source_path=path,
            source_field="id",
            canon_layer=data.get("canon_layer", "character_baseline"),
            status=canon_status(data.get("canon_status"), "stable"),
            node_status="confirmed",
            confidence=1.0,
            aliases=data.get("aliases", []),
            tags=["character_card"],
            source_excerpt=data.get("role", data.get("name", "")),
            derived_from="character_card",
            needs_confirmation=False,
        )
        status = canon_status(data.get("canon_status"), "stable")
        layer = data.get("canon_layer", "character_baseline")
        for field in ("role",):
            builder.add_source_mentions(
                subject_id=subject["id"],
                text=data.get(field),
                source_path=path,
                source_field=field,
                canon_layer=layer,
                status=status,
            )
            add_chapter_appearances(
                builder,
                subject_id=subject["id"],
                text=data.get(field),
                source_path=path,
                source_field=field,
                canon_layer=layer,
                status=status,
            )
        for field in ("core_traits", "scene_rules"):
            for index, value in enumerate(data.get(field, [])):
                source_field = f"{field}[{index}]"
                builder.add_source_mentions(
                    subject_id=subject["id"],
                    text=value,
                    source_path=path,
                    source_field=source_field,
                    canon_layer=layer,
                    status=status,
                )
        voice = data.get("voice", {})
        if isinstance(voice, dict):
            for key, value in voice.items():
                builder.add_source_mentions(
                    subject_id=subject["id"],
                    text=value,
                    source_path=path,
                    source_field=f"voice.{key}",
                    canon_layer=layer,
                    status=status,
                )
        state = data.get("volume_01_state", {})
        if isinstance(state, dict):
            for key, value in state.items():
                state_status = volume_state_status(key, value)
                state_layer = layer_for_status(state_status)
                source_field = f"volume_01_state.{key}"
                builder.add_source_mentions(
                    subject_id=subject["id"],
                    text=value,
                    source_path=path,
                    source_field=source_field,
                    canon_layer=state_layer,
                    status=state_status,
                    volume="第一卷",
                    confidence=0.62,
                )
                add_chapter_appearances(
                    builder,
                    subject_id=subject["id"],
                    text=value,
                    source_path=path,
                    source_field=source_field,
                    canon_layer=state_layer,
                    status=state_status,
                    confidence=0.72,
                )


def build_factions(builder: StoryGraphBuilder) -> None:
    path = ROOT / "novel_assistant/knowledge_base/factions/factions.json"
    if not path.exists():
        return
    data = load_json(path)
    status = canon_status(data.get("canon_status"), "stable")
    layer = data.get("canon_layer", "faction_definition")
    for index, faction in enumerate(data.get("factions", [])):
        subject = builder.add_node(
            node_id=faction.get("id") or f"faction_{stable_hash(faction.get('name'), index)[:8]}",
            name=faction.get("name", ""),
            node_type="faction",
            source_path=path,
            source_field=f"factions[{index}]",
            canon_layer=layer,
            status=status,
            node_status="confirmed",
            confidence=1.0,
            aliases=faction.get("aliases", []),
            tags=["faction_card"],
            source_excerpt=faction.get("position", faction.get("name", "")),
            derived_from="faction_card",
            needs_confirmation=False,
        )
        for field in ("position", "logic", "volume_01_usage"):
            value = faction.get(field)
            values = value if isinstance(value, list) else [value]
            field_status = "planned" if field == "volume_01_usage" else status
            field_layer = "plot_planning" if field_status == "planned" else layer
            for item_index, item in enumerate(values):
                source_field = f"factions[{index}].{field}" + (f"[{item_index}]" if isinstance(value, list) else "")
                builder.add_source_mentions(
                    subject_id=subject["id"],
                    text=item,
                    source_path=path,
                    source_field=source_field,
                    canon_layer=field_layer,
                    status=field_status,
                    volume="第一卷" if field == "volume_01_usage" else None,
                )
                add_chapter_appearances(
                    builder,
                    subject_id=subject["id"],
                    text=item,
                    source_path=path,
                    source_field=source_field,
                    canon_layer=field_layer,
                    status=field_status,
                    confidence=0.72,
                )


def build_glossary(builder: StoryGraphBuilder) -> None:
    path = ROOT / "novel_assistant/knowledge_base/glossary/glossary.json"
    if not path.exists():
        return
    data = load_json(path)
    for index, term in enumerate(data.get("terms", [])):
        name = term.get("term", "")
        category = term.get("category", "")
        matches = builder.find_node_ids(name)
        node_type = builder.nodes[matches[0]]["type"] if matches else CATEGORY_NODE_TYPE.get(category, "term")
        status = "planned" if category in {"plot_device", "artifact"} else canon_status(data.get("canon_status"), "stable")
        layer = "plot_planning" if status == "planned" else data.get("canon_layer", "terminology")
        subject = builder.add_node(
            node_id=matches[0] if matches else f"{node_type}_{stable_hash(name)[:12]}",
            name=name,
            node_type=node_type,
            source_path=path,
            source_field=f"terms[{index}]",
            canon_layer=layer,
            status=status,
            node_status="confirmed",
            confidence=0.96,
            aliases=[name],
            tags=["glossary", category],
            source_excerpt=term.get("definition", name),
            derived_from="glossary_json",
            needs_confirmation=False,
        )
        for field in ("definition", "usage_rule"):
            builder.add_source_mentions(
                subject_id=subject["id"],
                text=term.get(field),
                source_path=path,
                source_field=f"terms[{index}].{field}",
                canon_layer=layer,
                status=status,
            )
            add_chapter_appearances(
                builder,
                subject_id=subject["id"],
                text=term.get(field),
                source_path=path,
                source_field=f"terms[{index}].{field}",
                canon_layer=layer,
                status=status,
                confidence=0.68,
            )


def wiki_status(value: str) -> str:
    if value == "observing":
        return "reference"
    return canon_status(value, "stable")


def wiki_confidence(status: str) -> float:
    if status == "stable":
        return 0.94
    if status == "current_draft":
        return 0.78
    if status in {"planned", "outline_draft"}:
        return 0.58
    if status == "reference":
        return 0.52
    return 0.46


def build_wiki_pages(builder: StoryGraphBuilder, config: dict[str, Any]) -> None:
    try:
        import build_wiki_index
    except ImportError:
        return

    wiki = build_wiki_index.load_or_build(config)
    pages = wiki.get("pages", [])
    links = wiki.get("links", [])
    page_node_ids: dict[str, str] = {}

    for page in pages:
        kind = str(page.get("kind", "")).strip()
        scope = str(page.get("scope", "")).strip()
        if kind in WIKI_NON_STORY_KINDS or scope == "methodology":
            continue
        node_type = WIKI_KIND_NODE_TYPE.get(kind, "term")
        status = wiki_status(str(page.get("status", "")))
        layer = page.get("canon_layer") or WIKI_KIND_CANON_LAYER.get(kind, "terminology")
        path = ROOT / normalize_path(page.get("path", ""))
        if not path.exists():
            continue
        subject = builder.add_node(
            node_id=page.get("id") or f"wiki_{stable_hash(page.get('path'))[:12]}",
            name=page.get("title", page.get("id", "")),
            node_type=node_type,
            source_path=path,
            source_field="frontmatter.id",
            canon_layer=layer,
            status=status,
            node_status="confirmed" if status in {"stable", "current_draft", "reference"} else "derived",
            confidence=wiki_confidence(status),
            aliases=page.get("aliases", []),
            tags=["wiki", kind, scope] + page.get("tags", []),
            source_excerpt=page.get("summary") or page.get("title", ""),
            derived_from="wiki_page",
            needs_confirmation=False if status in {"stable", "current_draft", "reference"} else True,
        )
        page_node_ids[page["id"]] = subject["id"]
        builder.add_source_mentions(
            subject_id=subject["id"],
            text=page.get("text", ""),
            source_path=path,
            source_field="body",
            canon_layer=layer,
            status=status,
            confidence=0.54,
        )
        add_chapter_appearances(
            builder,
            subject_id=subject["id"],
            text=page.get("text", ""),
            source_path=path,
            source_field="body",
            canon_layer=layer,
            status=status,
            confidence=0.58,
        )

    for link in links:
        source_id = page_node_ids.get(link.get("source_id", ""))
        target_id = page_node_ids.get(link.get("target_id", ""))
        if not source_id or not target_id:
            continue
        source_page_path = ROOT / normalize_path(link.get("source_path", ""))
        if not source_page_path.exists():
            continue
        source_node = builder.nodes.get(source_id, {})
        status = source_node.get("canon_status", "reference")
        layer = source_node.get("canon_layer", "terminology")
        builder.add_edge(
            subject_id=source_id,
            predicate="source_mentions",
            object_id=target_id,
            source_path=source_page_path,
            source_field=link.get("source_field", "link"),
            canon_layer=layer,
            status=status,
            source_excerpt=link.get("context") or link.get("label") or link.get("target", ""),
            confidence=0.62,
            derived_from="wiki_explicit_link",
            node_status="confirmed" if status in {"stable", "current_draft", "reference"} else "derived",
        )


def build_chapter_plans(builder: StoryGraphBuilder) -> None:
    path = ROOT / "novel_assistant/knowledge_base/chapter_plans/volume_01.json"
    if not path.exists():
        return
    data = load_json(path)
    volume = data.get("volume", "第一卷")
    for index, chapter in enumerate(data.get("chapters", [])):
        status = canon_status(chapter.get("status"), "planned")
        layer = layer_for_status(status, "draft_continuity")
        number = int(chapter.get("number"))
        subject = builder.ensure_chapter_node(
            number,
            title=chapter.get("title"),
            source_path=path,
            source_field=f"chapters[{index}]",
            canon_layer=layer,
            status=status,
            confidence=0.96,
            node_status="confirmed",
        )
        location_text = chapter.get("location")
        if location_text:
            location = builder.ensure_named_node(
                location_text,
                node_type_hint="location",
                source_path=path,
                source_field=f"chapters[{index}].location",
                canon_layer=layer,
                status=status,
                confidence=0.68,
                derived_from="chapter_plan.location",
            )
            builder.add_edge(
                subject_id=subject["id"],
                predicate="located_at",
                object_id=location["id"],
                source_path=path,
                source_field=f"chapters[{index}].location",
                canon_layer=layer,
                status=status,
                source_excerpt=location_text,
                chapter=number,
                volume=volume,
                confidence=0.78,
                derived_from="chapter_plan.location",
            )
        for field in ("function", "hook", "location"):
            builder.add_source_mentions(
                subject_id=subject["id"],
                text=chapter.get(field),
                source_path=path,
                source_field=f"chapters[{index}].{field}",
                canon_layer=layer,
                status=status,
                chapter=number,
                volume=volume,
            )


def build_timeline(builder: StoryGraphBuilder) -> None:
    path = ROOT / "novel_assistant/knowledge_base/timelines/volume_01.json"
    if not path.exists():
        return
    data = load_json(path)
    volume = data.get("volume", "第一卷")
    for index, item in enumerate(data.get("timeline", [])):
        status = canon_status(item.get("status"), "current_draft")
        layer = layer_for_status(status)
        label = item.get("label") or f"事件{index}"
        subject = builder.add_node(
            node_id=f"event_timeline_{stable_hash(volume, item.get('order'), label)[:12]}",
            name=label,
            node_type="event",
            source_path=path,
            source_field=f"timeline[{index}]",
            canon_layer=layer,
            status=status,
            node_status="confirmed",
            confidence=0.9,
            aliases=[label],
            tags=["timeline_event"],
            source_excerpt=item.get("event"),
            derived_from="timeline_json",
            needs_confirmation=False,
        )
        text = f"{label} {item.get('event', '')}"
        for number in sorted(set(extract_chapter_numbers(label) + extract_chapter_numbers(item.get("event")) + source_ref_chapter_numbers(item.get("source_refs", [])))):
            chapter = builder.ensure_chapter_node(
                number,
                title=None,
                source_path=path,
                source_field=f"timeline[{index}]",
                canon_layer=layer,
                status=status,
                node_status="derived",
                confidence=0.68,
            )
            builder.add_edge(
                subject_id=subject["id"],
                predicate="appears_in_chapter",
                object_id=chapter["id"],
                source_path=path,
                source_field=f"timeline[{index}]",
                canon_layer=layer,
                status=status,
                source_excerpt=text,
                chapter=number,
                volume=volume,
                confidence=0.78,
                derived_from="timeline_json.chapter_reference",
            )
        builder.add_source_mentions(
            subject_id=subject["id"],
            text=text,
            source_path=path,
            source_field=f"timeline[{index}].event",
            canon_layer=layer,
            status=status,
            volume=volume,
        )


def build_timeline_positions(builder: StoryGraphBuilder) -> None:
    path = ROOT / "novel_assistant/knowledge_base/timeline_positions/volume_01.json"
    if not path.exists():
        return
    data = load_json(path)
    volume = data.get("scope", "volume_01")
    for chapter_index, chapter in enumerate(data.get("chapters", [])):
        status = canon_status(chapter.get("status"), "current_draft")
        layer = layer_for_status(status, "draft_continuity")
        chapter_number = chapter.get("chapter")
        chapter_node = builder.ensure_chapter_node(
            int(chapter_number),
            title=chapter.get("title"),
            source_path=path,
            source_field=f"chapters[{chapter_index}]",
            canon_layer=layer,
            status=status,
            node_status="confirmed",
            confidence=0.92,
        )
        for loc_index, location_name in enumerate(chapter.get("locations", [])):
            location = builder.ensure_named_node(
                location_name,
                node_type_hint="location",
                source_path=path,
                source_field=f"chapters[{chapter_index}].locations[{loc_index}]",
                canon_layer=layer,
                status=status,
                confidence=0.68,
                derived_from="timeline_positions.location",
            )
            builder.add_edge(
                subject_id=chapter_node["id"],
                predicate="located_at",
                object_id=location["id"],
                source_path=path,
                source_field=f"chapters[{chapter_index}].locations[{loc_index}]",
                canon_layer=layer,
                status=status,
                source_excerpt=location_name,
                chapter=chapter_number,
                volume=volume,
                confidence=0.78,
                derived_from="timeline_positions.chapter_location",
            )
        for position_index, position in enumerate(chapter.get("positions", [])):
            subject = builder.ensure_named_node(
                position.get("character", ""),
                node_type_hint="character",
                source_path=path,
                source_field=f"chapters[{chapter_index}].positions[{position_index}].character",
                canon_layer=layer,
                status=status,
                confidence=0.7,
                derived_from="timeline_positions.character",
            )
            base_field = f"chapters[{chapter_index}].positions[{position_index}]"
            builder.add_edge(
                subject_id=subject["id"],
                predicate="appears_in_chapter",
                object_id=chapter_node["id"],
                source_path=path,
                source_field=base_field,
                canon_layer=layer,
                status=status,
                source_excerpt=position,
                chapter=chapter_number,
                volume=volume,
                confidence=0.9,
                derived_from="timeline_positions.position",
            )
            add_detected_location_edges(
                builder,
                subject_id=subject["id"],
                where_text=position.get("where"),
                source_path=path,
                source_field=f"{base_field}.where",
                canon_layer=layer,
                status=status,
                chapter=chapter_number,
                volume=volume,
            )
            for interact_index, target_name in enumerate(position.get("meets_or_interacts", [])):
                target = builder.ensure_named_node(
                    target_name,
                    node_type_hint="character",
                    source_path=path,
                    source_field=f"{base_field}.meets_or_interacts[{interact_index}]",
                    canon_layer=layer,
                    status=status,
                    confidence=0.64,
                    derived_from="timeline_positions.interaction_target",
                )
                builder.add_edge(
                    subject_id=subject["id"],
                    predicate="met_or_interacted_with",
                    object_id=target["id"],
                    source_path=path,
                    source_field=f"{base_field}.meets_or_interacts[{interact_index}]",
                    canon_layer=layer,
                    status=status,
                    source_excerpt=target_name,
                    chapter=chapter_number,
                    volume=volume,
                    confidence=0.88,
                    derived_from="timeline_positions.meets_or_interacts",
                )
                builder.add_edge(
                    subject_id=target["id"],
                    predicate="appears_in_chapter",
                    object_id=chapter_node["id"],
                    source_path=path,
                    source_field=f"{base_field}.meets_or_interacts[{interact_index}]",
                    canon_layer=layer,
                    status=status,
                    source_excerpt=target_name,
                    chapter=chapter_number,
                    volume=volume,
                    confidence=0.72,
                    derived_from="timeline_positions.interaction_implies_presence",
                )
            for change_index, change in enumerate(position.get("relation_changes", [])):
                builder.add_source_mentions(
                    subject_id=subject["id"],
                    text=change,
                    source_path=path,
                    source_field=f"{base_field}.relation_changes[{change_index}]",
                    canon_layer=layer,
                    status=status,
                    chapter=chapter_number,
                    volume=volume,
                )


def build_knowledge_boundaries(builder: StoryGraphBuilder) -> None:
    path = ROOT / "novel_assistant/knowledge_base/knowledge_boundaries/volume_01.json"
    if not path.exists():
        return
    data = load_json(path)
    volume = data.get("scope", "volume_01")
    for chapter_index, chapter in enumerate(data.get("chapters", [])):
        status = canon_status(chapter.get("status"), "current_draft")
        layer = layer_for_status(status, "knowledge_boundary")
        chapter_number = chapter.get("chapter")
        chapter_node = builder.ensure_chapter_node(
            int(chapter_number),
            title=chapter.get("title"),
            source_path=path,
            source_field=f"chapters[{chapter_index}]",
            canon_layer=layer,
            status=status,
            node_status="confirmed",
            confidence=0.88,
        )
        for boundary_index, boundary in enumerate(chapter.get("boundary", [])):
            subject = builder.ensure_named_node(
                boundary.get("character", ""),
                node_type_hint="character",
                source_path=path,
                source_field=f"chapters[{chapter_index}].boundary[{boundary_index}].character",
                canon_layer=layer,
                status=status,
                confidence=0.7,
                derived_from="knowledge_boundaries.character",
            )
            builder.add_edge(
                subject_id=subject["id"],
                predicate="appears_in_chapter",
                object_id=chapter_node["id"],
                source_path=path,
                source_field=f"chapters[{chapter_index}].boundary[{boundary_index}]",
                canon_layer=layer,
                status=status,
                source_excerpt=boundary,
                chapter=chapter_number,
                volume=volume,
                confidence=0.78,
                derived_from="knowledge_boundaries.chapter_state",
            )
            for field, predicate in (
                ("knows", "knows"),
                ("does_not_know", "does_not_know"),
                ("misbelieves_or_underestimates", "misreads"),
            ):
                for item_index, statement in enumerate(boundary.get(field, [])):
                    add_knowledge_edge(
                        builder,
                        subject_id=subject["id"],
                        predicate=predicate,
                        statement=statement,
                        source_path=path,
                        source_field=f"chapters[{chapter_index}].boundary[{boundary_index}].{field}[{item_index}]",
                        canon_layer=layer,
                        status=status,
                        chapter=chapter_number,
                        volume=volume,
                    )


def build_foreshadowing(builder: StoryGraphBuilder) -> None:
    path = ROOT / "novel_assistant/knowledge_base/foreshadowing/volume_01.json"
    if not path.exists():
        return
    data = load_json(path)
    volume = data.get("volume", "第一卷")
    for index, record in enumerate(data.get("threads", [])):
        status = canon_status(record.get("status"), "current_draft" if index < 4 else "planned")
        layer = layer_for_status(status, "information_boundary")
        subject = builder.add_node(
            node_id=record.get("id") or f"foreshadow_{stable_hash(record.get('name'), index)[:10]}",
            name=record.get("name", f"伏笔{index}"),
            node_type="event",
            source_path=path,
            source_field=f"threads[{index}]",
            canon_layer=layer,
            status=status,
            node_status="confirmed",
            confidence=0.88,
            aliases=[record.get("name", "")],
            tags=["foreshadowing"],
            source_excerpt=record.get("introduced", record.get("name", "")),
            derived_from="foreshadowing_json",
            needs_confirmation=False,
        )
        for field in ("introduced", "meaning_known_to_reader", "meaning_known_to_characters", "payoff", "risk"):
            value = record.get(field)
            source_field = f"threads[{index}].{field}"
            builder.add_source_mentions(
                subject_id=subject["id"],
                text=value,
                source_path=path,
                source_field=source_field,
                canon_layer=layer,
                status=status,
                volume=volume,
            )
            add_chapter_appearances(
                builder,
                subject_id=subject["id"],
                text=value,
                source_path=path,
                source_field=source_field,
                canon_layer=layer,
                status=status,
                volume=volume,
                confidence=0.68,
            )


def build_info_debts(builder: StoryGraphBuilder) -> None:
    path = ROOT / "novel_assistant/knowledge_base/info_debts/volume_01.json"
    if not path.exists():
        return
    data = load_json(path)
    volume = data.get("scope", "volume_01")
    for index, record in enumerate(data.get("items", [])):
        status = canon_status(record.get("status"), "current_draft")
        layer = layer_for_status(status, "information_boundary")
        subject = builder.add_node(
            node_id=record.get("id") or f"info_debt_{stable_hash(record.get('name'), index)[:10]}",
            name=record.get("name", f"信息债{index}"),
            node_type="event",
            source_path=path,
            source_field=f"items[{index}]",
            canon_layer=layer,
            status=status,
            node_status="confirmed",
            confidence=0.88,
            aliases=[record.get("name", "")],
            tags=["info_debt", record.get("type", "")],
            source_excerpt=record.get("reader_knows", record.get("name", "")),
            derived_from="info_debts_json",
            needs_confirmation=False,
        )
        planted = record.get("planted_at", {})
        if isinstance(planted, dict):
            for number in extract_chapter_numbers(planted.get("chapter")):
                chapter = builder.ensure_chapter_node(
                    number,
                    title=planted.get("title"),
                    source_path=path,
                    source_field=f"items[{index}].planted_at",
                    canon_layer=layer,
                    status=status,
                    node_status="confirmed",
                    confidence=0.86,
                )
                builder.add_edge(
                    subject_id=subject["id"],
                    predicate="appears_in_chapter",
                    object_id=chapter["id"],
                    source_path=path,
                    source_field=f"items[{index}].planted_at",
                    canon_layer=layer,
                    status=status,
                    source_excerpt=planted,
                    chapter=number,
                    volume=volume,
                    confidence=0.86,
                    derived_from="info_debts.planted_at",
                )
        payoff = record.get("expected_payoff", {})
        if isinstance(payoff, dict):
            for number in extract_chapter_numbers(payoff.get("chapter")):
                chapter = builder.ensure_chapter_node(
                    number,
                    title=payoff.get("title"),
                    source_path=path,
                    source_field=f"items[{index}].expected_payoff",
                    canon_layer="plot_planning",
                    status="planned",
                    node_status="derived",
                    confidence=0.68,
                )
                builder.add_edge(
                    subject_id=subject["id"],
                    predicate="depends_on",
                    object_id=chapter["id"],
                    source_path=path,
                    source_field=f"items[{index}].expected_payoff",
                    canon_layer="plot_planning",
                    status="planned",
                    source_excerpt=payoff,
                    chapter=number,
                    volume=volume,
                    confidence=0.72,
                    derived_from="info_debts.expected_payoff",
                )
        for field in ("reader_knows", "risk"):
            builder.add_source_mentions(
                subject_id=subject["id"],
                text=record.get(field),
                source_path=path,
                source_field=f"items[{index}].{field}",
                canon_layer=layer,
                status=status,
                volume=volume,
            )
        for who_index, item in enumerate(record.get("who_knows", [])):
            if not isinstance(item, dict):
                continue
            actor = builder.ensure_named_node(
                item.get("character", ""),
                node_type_hint="character",
                source_path=path,
                source_field=f"items[{index}].who_knows[{who_index}].character",
                canon_layer=layer,
                status=status,
                confidence=0.66,
                derived_from="info_debts.who_knows.character",
            )
            for field, predicate in (("knows", "knows"), ("does_not_know", "does_not_know")):
                add_knowledge_edge(
                    builder,
                    subject_id=actor["id"],
                    predicate=predicate,
                    statement=item.get(field, ""),
                    source_path=path,
                    source_field=f"items[{index}].who_knows[{who_index}].{field}",
                    canon_layer=layer,
                    status=status,
                    chapter=None,
                    volume=volume,
                )
            builder.add_edge(
                subject_id=actor["id"],
                predicate="source_mentions",
                object_id=subject["id"],
                source_path=path,
                source_field=f"items[{index}].who_knows[{who_index}]",
                canon_layer=layer,
                status=status,
                source_excerpt=item,
                volume=volume,
                confidence=0.68,
                derived_from="info_debts.who_knows",
            )


FAMILY_RELATION_PATTERN = re.compile(
    r"(?P<owner>[\u4e00-\u9fffA-Za-z·]{1,16}?)"
    r"的(?P<relation>大儿子|小儿子|长子|次子|三子|儿子|女儿|学徒|弟子|助手|伙计|妻子|丈夫|侄女|侄子)"
)

PERIODIC_PRACTICE_PATTERN = re.compile(
    r"(?:今天是|明天是|昨日是|昨天是|这天是|那天是)(?P<name>[\u4e00-\u9fffA-Za-z]{1,5}?日)"
)

MANUSCRIPT_OBJECT_PATTERN = re.compile(
    r"(?P<object>[\u4e00-\u9fffA-Za-z]{1,10}(?:箱|匣|盒|瓶|袋|包裹|信封|货物|文书|卷轴))"
)

BUSINESS_LOCATION_PATTERN = re.compile(
    r"(?P<location>[\u4e00-\u9fffA-Za-z]{1,8}(?:铺|店|馆|坊|工坊|药行|酒馆|诊所|驿站))"
)

INVALID_OWNER_LABELS = {
    "他",
    "她",
    "它",
    "他们",
    "她们",
    "自己",
    "这个",
    "那个",
    "有人",
    "所有人",
    "镇上",
    "小镇",
    "今天",
    "昨天",
    "明天",
    "事情",
}

PUBLIC_VISIBILITY_MARKERS = ("镇上", "门口", "街", "广场", "市场", "集市", "人都知道", "大家", "所有人", "公告")
DELIVERY_MARKERS = ("递给", "交给", "送给", "送来", "寄来", "抵达", "收货", "接过", "拿到", "收到", "搬到")
OBJECT_NOISE_MARKERS = ("会", "把", "被", "让", "问", "说", "看", "知道", "觉得", "可以", "不能", "没有", "已经", "不是", "里面")
QUANTITY_OBJECT_PATTERN = re.compile(r"^[一二两三四五六七八九十几\d]+[只封个件瓶袋箱盒匣]$")


OWNER_CONTEXT_SEPARATORS = (
    "\u77e5\u9053",  # 知道
    "\u542c\u8bf4",  # 听说
    "\u770b\u89c1",  # 看见
    "\u770b\u5230",  # 看到
    "\u8bb0\u5f97",  # 记得
    "\u60f3\u8d77",  # 想起
)

OBJECT_ACTION_MARKERS = (
    "\u62ce\u7740",  # 拎着
    "\u62ff\u7740",  # 拿着
    "\u63d0\u7740",  # 提着
    "\u6367\u7740",  # 捧着
    "\u63e1\u7740",  # 握着
    "\u62b1\u7740",  # 抱着
    "\u653e\u8fdb",  # 放进
    "\u585e\u8fdb",  # 塞进
    "\u6536\u8fdb",  # 收进
    "\u53d6\u51fa",  # 取出
    "\u638f\u51fa",  # 掏出
    "\u9012\u7ed9",  # 递给
    "\u4ea4\u7ed9",  # 交给
    "\u63a5\u8fc7",  # 接过
    "\u642c\u5230",  # 搬到
    "\u642c\u8fdb",  # 搬进
    "\u653e\u5728",  # 放在
    "\u6253\u5f00",  # 打开
    "\u5408\u4e0a",  # 合上
    "\u4ece",  # 从
    "\u628a",  # 把
    "\u5c06",  # 将
)

OBJECT_QUANTITY_PREFIXES = (
    "\u4e00\u53ea",  # 一只
    "\u4e00\u5c01",  # 一封
    "\u4e00\u4e2a",  # 一个
    "\u4e00\u4ef6",  # 一件
    "\u4e00\u53e0",  # 一叠
    "\u51e0\u53ea",  # 几只
    "\u51e0\u5c01",  # 几封
    "\u51e0\u4ef6",  # 几件
    "\u4e24\u53ea",  # 两只
    "\u4e24\u5c01",  # 两封
    "\u4e24\u4ef6",  # 两件
    "\u516d\u53ea",  # 六只
    "\u516d\u74f6",  # 六瓶
)

LOW_SIGNAL_OBJECT_LABELS = {
    "\u8863\u888b",  # 衣袋
    "\u53e3\u888b",  # 口袋
    "\u8896\u53e3",  # 袖口
    "\u638c\u5fc3",  # 掌心
    "\u624b\u91cc",  # 手里
}

OBJECT_METAPHOR_MARKERS = (
    "\u770b\u4e0a\u53bb\u50cf",  # 看上去像
    "\u597d\u50cf",  # 好像
    "\u4eff\u4f5b",  # 仿佛
    "\u50cf",  # 像
)


def load_manuscript_status_registry(config: dict[str, Any]) -> dict[str, Any]:
    path = ROOT / config.get("manuscript_status_registry", MANUSCRIPT_STATUS_REGISTRY)
    if not path.exists():
        return {"files": []}
    return load_json(path)


def chapter_number_from_path(path: Path) -> int | None:
    match = re.match(r"(\d{1,2})[_-]", path.name)
    if match:
        return int(match.group(1))
    return None


def markdown_title(path: Path, text: str) -> str:
    for line in text.splitlines():
        match = re.match(r"#\s+(.+?)\s*$", line)
        if match:
            return clean_name(match.group(1))
    stem = path.stem
    return re.sub(r"^\d{1,2}[_-]", "", stem)


def manuscript_status(entry: dict[str, Any]) -> str:
    return str(entry.get("manuscript_state") or entry.get("state") or "working_draft")


def manuscript_edge_status(state: str) -> str:
    return "confirmed" if state == "accepted_manuscript" else "derived"


def first_node(builder: StoryGraphBuilder, name: str) -> dict[str, Any] | None:
    ids = builder.find_node_ids(name)
    if not ids:
        return None
    return builder.nodes[ids[0]]


def find_unique_suffix_node(builder: StoryGraphBuilder, label: str, node_type: str) -> dict[str, Any] | None:
    label = clean_name(label)
    if not label:
        return None
    exact = first_node(builder, label)
    if exact and exact.get("type") == node_type:
        return exact
    candidates = [
        node
        for node in builder.nodes.values()
        if node.get("type") == node_type
        and (
            str(node.get("name", "")).endswith(label)
            or any(str(alias).endswith(label) for alias in node.get("aliases", []))
        )
    ]
    if len(candidates) == 1:
        return candidates[0]
    return None


def owner_label_is_valid(owner_label: str) -> bool:
    owner_label = clean_name(owner_label)
    if len(owner_label) < 2 or owner_label in INVALID_OWNER_LABELS:
        return False
    if owner_label.endswith(("说", "问", "看", "把", "被", "给", "在", "是")):
        return False
    return True


def normalize_owner_label(owner_label: str) -> str:
    owner_label = clean_name(owner_label)
    for separator in OWNER_CONTEXT_SEPARATORS:
        if separator in owner_label:
            owner_label = owner_label.rsplit(separator, 1)[-1]
            break
    for separator in ("是", "替", "对着", "对", "给", "把", "被", "向", "从", "在", "问", "说", "看", "帮"):
        if separator in owner_label:
            owner_label = owner_label.rsplit(separator, 1)[-1]
    return clean_name(owner_label)


def infer_location_from_owner(owner_label: str) -> str | None:
    owner_label = clean_name(owner_label)
    for suffix in ("掌柜", "老板娘", "老板", "主人", "管事"):
        if owner_label.endswith(suffix) and len(owner_label) > len(suffix):
            return owner_label[: -len(suffix)]
    return None


def normalize_location_label(location_label: str) -> str:
    location_label = clean_name(location_label)
    for marker in ("搬到", "搬进", "送到", "送进", "运到", "运进", "抵达"):
        if marker in location_label:
            location_label = location_label.rsplit(marker, 1)[-1]
            break
    for prefix in ("连", "在", "到", "从", "进", "去", "往", "向", "把", "将"):
        if location_label.startswith(prefix) and len(location_label) > len(prefix) + 1:
            location_label = location_label[len(prefix) :]
            break
    return clean_name(location_label)


def practice_label_is_valid(practice_label: str) -> bool:
    practice_label = clean_name(practice_label)
    if len(practice_label) < 2 or len(practice_label) > 6:
        return False
    if practice_label in {"昨日", "昨天", "今日", "今天", "明日", "明天", "节日"}:
        return False
    if practice_label.endswith("节日"):
        return False
    return True


def object_label_is_valid(object_label: str) -> bool:
    object_label = clean_name(object_label)
    if len(object_label) < 2 or len(object_label) > 10:
        return False
    if object_label in LOW_SIGNAL_OBJECT_LABELS:
        return False
    if any(marker in object_label for marker in OBJECT_ACTION_MARKERS):
        return False
    if any(marker in object_label for marker in OBJECT_NOISE_MARKERS):
        return False
    if QUANTITY_OBJECT_PATTERN.match(object_label):
        return False
    return True


def strip_object_quantity_prefix(object_label: str) -> str:
    for prefix in OBJECT_QUANTITY_PREFIXES:
        if object_label.startswith(prefix) and len(object_label) > len(prefix) + 1:
            return object_label[len(prefix) :]
    return object_label


def normalize_object_label(object_label: str) -> str:
    object_label = clean_name(object_label)
    for marker in OBJECT_ACTION_MARKERS:
        if marker in object_label:
            object_label = object_label.rsplit(marker, 1)[-1]
            break
    object_label = strip_object_quantity_prefix(object_label)
    for marker in ("把", "将"):
        if marker in object_label:
            object_label = object_label.rsplit(marker, 1)[-1]
            break
    if "的" in object_label:
        object_label = object_label.rsplit("的", 1)[-1]
    for prefix in (
        "一只",
        "一封",
        "一个",
        "一件",
        "几只",
        "几封",
        "几件",
        "两只",
        "两封",
        "两件",
        "六只",
        "六瓶",
    ):
        if object_label.startswith(prefix) and len(object_label) > len(prefix) + 1:
            object_label = object_label[len(prefix) :]
            break
    object_label = strip_object_quantity_prefix(object_label)
    return clean_name(object_label)


def object_match_is_informative(line: str, start: int, end: int, object_label: str) -> bool:
    object_label = clean_name(object_label)
    if not object_label or object_label in LOW_SIGNAL_OBJECT_LABELS:
        return False
    before = clean_name(line[max(0, start - 16) : start])
    raw_span = clean_name(line[start:end])
    if any(before.endswith(marker) or raw_span.startswith(marker) for marker in OBJECT_METAPHOR_MARKERS):
        return False
    return True


def line_locations(
    builder: StoryGraphBuilder,
    *,
    line: str,
    source_path: Path,
    source_field: str,
    status: str,
    source_authority: str,
    confidence: float,
) -> list[dict[str, Any]]:
    locations = [
        node
        for node in builder.mentioned_nodes(line)
        if node.get("type") == "location"
        and node.get("source_authority") != "superseded"
        and has_standalone_location_mention(line, node.get("name", ""))
    ]
    seen = {node["id"] for node in locations}
    for match in BUSINESS_LOCATION_PATTERN.finditer(line):
        label = normalize_location_label(match.group("location"))
        if not label:
            continue
        location = builder.ensure_named_node(
            label,
            node_type_hint="location",
            source_path=source_path,
            source_field=source_field,
            canon_layer="draft_continuity",
            status=status,
            confidence=max(0.38, confidence - 0.08),
            derived_from="manuscript.location_candidate",
            tags=["manuscript_derived", "location_candidate"],
            source_authority=source_authority,
            source_excerpt=line,
        )
        if location["id"] not in seen:
            seen.add(location["id"])
            locations.append(location)
    return locations


def candidate_recipients(builder: StoryGraphBuilder, line: str) -> list[dict[str, Any]]:
    return [
        node
        for node in builder.mentioned_nodes(line)
        if node.get("type") == "character" and node.get("source_authority") != "superseded"
    ]


def recipient_explicitly_targeted(line: str, recipient: dict[str, Any]) -> bool:
    names = [recipient.get("name", "")] + list(recipient.get("aliases", []))
    names = [clean_name(name) for name in names if clean_name(name)]
    for name in names:
        name_position = line.find(name)
        while name_position >= 0:
            for marker in ("递给", "交给", "送给"):
                marker_position = line.find(marker)
                while marker_position >= 0:
                    if marker_position < name_position <= marker_position + 24:
                        return True
                    marker_position = line.find(marker, marker_position + len(marker))
            for marker in ("接过", "拿到", "收到"):
                marker_position = line.find(marker)
                while marker_position >= 0:
                    if 0 <= name_position < marker_position and marker_position - name_position <= 16:
                        between = line[name_position:marker_position]
                        if any(source_marker in between for source_marker in ("寄来", "送来", "递来", "交来")):
                            marker_position = line.find(marker, marker_position + len(marker))
                            continue
                        return True
                    marker_position = line.find(marker, marker_position + len(marker))
            name_position = line.find(name, name_position + len(name))
    return False


def location_explicitly_targeted(line: str, location: dict[str, Any]) -> bool:
    names = [location.get("name", "")] + list(location.get("aliases", []))
    names = [clean_name(name) for name in names if clean_name(name)]
    for name in names:
        location_position = line.find(name)
        while location_position >= 0:
            for marker in ("送到", "送进", "搬到", "搬进", "运到", "运进", "抵达"):
                marker_position = line.find(marker)
                while marker_position >= 0:
                    if marker_position < location_position <= marker_position + 18:
                        return True
                    marker_position = line.find(marker, marker_position + len(marker))
            location_position = line.find(name, location_position + len(name))
    return False


def marker_near_position(line: str, position: int, markers: tuple[str, ...], window: int = 48) -> bool:
    for marker in markers:
        start = line.find(marker)
        while start >= 0:
            if abs(start - position) <= window:
                return True
            start = line.find(marker, start + len(marker))
    return False


def has_standalone_location_mention(line: str, label: str) -> bool:
    label = clean_name(label)
    if not label:
        return False
    position = line.find(label)
    while position >= 0:
        end = position + len(label)
        if end >= len(line) or line[end] not in {"日"}:
            return True
        position = line.find(label, end)
    return False


def ensure_manuscript_practice(
    builder: StoryGraphBuilder,
    *,
    name: str,
    aliases: list[str],
    source_path: Path,
    source_field: str,
    source_excerpt: str,
    status: str,
    source_authority: str,
    confidence: float,
) -> dict[str, Any]:
    return builder.ensure_named_node(
        name,
        node_type_hint="practice",
        source_path=source_path,
        source_field=source_field,
        canon_layer="draft_continuity",
        status=status,
        confidence=confidence,
        derived_from="manuscript.practice_candidate",
        aliases=aliases,
        tags=["manuscript_derived", "practice_candidate"],
        source_authority=source_authority,
        source_excerpt=source_excerpt,
    )


def ensure_manuscript_object(
    builder: StoryGraphBuilder,
    *,
    name: str,
    aliases: list[str],
    source_path: Path,
    source_field: str,
    source_excerpt: str,
    status: str,
    source_authority: str,
    confidence: float,
) -> dict[str, Any]:
    return builder.ensure_named_node(
        name,
        node_type_hint="object",
        source_path=source_path,
        source_field=source_field,
        canon_layer="draft_continuity",
        status=status,
        confidence=confidence,
        derived_from="manuscript.object_candidate",
        aliases=aliases,
        tags=["manuscript_derived", "object_candidate"],
        source_authority=source_authority,
        source_excerpt=source_excerpt,
    )


def ensure_manuscript_character(
    builder: StoryGraphBuilder,
    *,
    name: str,
    aliases: list[str],
    source_path: Path,
    source_field: str,
    source_excerpt: str,
    status: str,
    source_authority: str,
    confidence: float,
    tags: list[str] | None = None,
) -> dict[str, Any]:
    return builder.ensure_named_node(
        name,
        node_type_hint="character",
        source_path=source_path,
        source_field=source_field,
        canon_layer="draft_continuity",
        status=status,
        confidence=confidence,
        derived_from="manuscript.character_candidate",
        aliases=aliases,
        tags=["manuscript_derived", "character_candidate"] + (tags or []),
        source_authority=source_authority,
        source_excerpt=source_excerpt,
    )


def add_manuscript_family_candidate(
    builder: StoryGraphBuilder,
    *,
    owner_label: str,
    relation: str,
    source_path: Path,
    source_field: str,
    line: str,
    chapter_node: dict[str, Any],
    chapter_number: int | None,
    status: str,
    source_authority: str,
    confidence: float,
) -> None:
    owner_label = normalize_owner_label(owner_label)
    if not owner_label_is_valid(owner_label):
        return
    owner_match = find_unique_suffix_node(builder, owner_label, "character")
    owner_name = owner_match.get("name", owner_label) if owner_match else owner_label
    owner = ensure_manuscript_character(
        builder,
        name=owner_name,
        aliases=[owner_label],
        source_path=source_path,
        source_field=source_field,
        source_excerpt=line,
        status=status,
        source_authority=source_authority,
        confidence=max(confidence, 0.58),
        tags=["household_anchor"],
    )
    compact_owner = owner_label
    child_name = f"{compact_owner}{relation}"
    aliases = [
        f"{owner_label}的{relation}",
        f"{owner_label}{relation}",
        f"{owner_name}的{relation}",
        f"{owner_name}{relation}",
    ]
    locations: list[dict[str, Any]] = []
    inferred_location = infer_location_from_owner(owner_label)
    if inferred_location:
        inferred = builder.ensure_named_node(
            inferred_location,
            node_type_hint="location",
            source_path=source_path,
            source_field=source_field,
            canon_layer="draft_continuity",
            status=status,
            confidence=max(0.38, confidence - 0.08),
            derived_from="manuscript.owner_location_candidate",
            tags=["manuscript_derived", "location_candidate"],
            source_authority=source_authority,
            source_excerpt=line,
        )
        locations.append(inferred)
    if relation in {"儿子", "大儿子", "小儿子", "长子", "次子", "三子"}:
        aliases.extend([f"{compact_owner}儿子", f"{compact_owner}孩子"])
    if relation == "女儿":
        aliases.extend([f"{compact_owner}女儿", f"{compact_owner}孩子"])
    for location in locations:
        location_name = location.get("name", "")
        if location_name:
            aliases.append(f"{location_name}{relation}")
            if relation in {"儿子", "大儿子", "小儿子", "长子", "次子", "三子", "女儿"}:
                aliases.append(f"{location_name}孩子")
    tags = ["family_candidate", relation]
    if "民兵" in line:
        tags.append("民兵")
    child = ensure_manuscript_character(
        builder,
        name=child_name,
        aliases=aliases,
        source_path=source_path,
        source_field=source_field,
        source_excerpt=line,
        status=status,
        source_authority=source_authority,
        confidence=confidence,
        tags=tags,
    )
    edge_status = manuscript_edge_status(source_authority if source_authority in MANUSCRIPT_STATE_TO_AUTHORITY else "working_draft")
    for subject in (owner, child):
        builder.add_edge(
            subject_id=subject["id"],
            predicate="appears_in_chapter",
            object_id=chapter_node["id"],
            source_path=source_path,
            source_field=source_field,
            canon_layer="draft_continuity",
            status=status,
            source_excerpt=line,
            chapter=chapter_number,
            volume="第一卷",
            confidence=confidence,
            derived_from="manuscript.appearance_candidate",
            node_status=edge_status,
            source_authority=source_authority,
        )
    if relation == "学徒":
        for location in locations:
            builder.add_edge(
                subject_id=child["id"],
                predicate="works_at",
                object_id=location["id"],
                source_path=source_path,
                source_field=source_field,
                canon_layer="draft_continuity",
                status=status,
                source_excerpt=line,
                chapter=chapter_number,
                volume="第一卷",
                confidence=confidence,
                derived_from="manuscript.apprenticeship_location_candidate",
                node_status="derived",
                source_authority=source_authority,
            )
    else:
        builder.add_edge(
            subject_id=child["id"],
            predicate="family_or_household_of",
            object_id=owner["id"],
            source_path=source_path,
            source_field=source_field,
            canon_layer="draft_continuity",
            status=status,
            source_excerpt=line,
            chapter=chapter_number,
            volume="第一卷",
            confidence=confidence,
            derived_from="manuscript.family_relation_candidate",
            node_status=edge_status,
            source_authority=source_authority,
        )
    for location in locations:
        builder.add_edge(
            subject_id=owner["id"],
            predicate="works_at",
            object_id=location["id"],
            source_path=source_path,
            source_field=source_field,
            canon_layer="draft_continuity",
            status=status,
            source_excerpt=line,
            chapter=chapter_number,
            volume="第一卷",
            confidence=max(0.42, confidence - 0.08),
            derived_from="manuscript.role_location_candidate",
            node_status="derived",
            source_authority=source_authority,
        )


def add_manuscript_logistics_candidates(
    builder: StoryGraphBuilder,
    *,
    line: str,
    source_path: Path,
    source_field: str,
    chapter_node: dict[str, Any],
    chapter_number: int | None,
    status: str,
    source_authority: str,
    confidence: float,
) -> None:
    locations = line_locations(
        builder,
        line=line,
        source_path=source_path,
        source_field=source_field,
        status=status,
        source_authority=source_authority,
        confidence=confidence,
    )
    recipients = candidate_recipients(builder, line)
    visible_to_public = any(marker in line for marker in PUBLIC_VISIBILITY_MARKERS)
    has_delivery = any(marker in line for marker in DELIVERY_MARKERS)

    practices: list[tuple[dict[str, Any], int]] = []
    for match in PERIODIC_PRACTICE_PATTERN.finditer(line):
        practice_name = clean_name(match.group("name"))
        if not practice_label_is_valid(practice_name):
            continue
        practice = ensure_manuscript_practice(
            builder,
            name=practice_name,
            aliases=[],
            source_path=source_path,
            source_field=source_field,
            source_excerpt=line,
            status=status,
            source_authority=source_authority,
            confidence=confidence,
        )
        practices.append((practice, match.start("name")))
        builder.add_edge(
            subject_id=chapter_node["id"],
            predicate="uses_practice",
            object_id=practice["id"],
            source_path=source_path,
            source_field=source_field,
            canon_layer="draft_continuity",
            status=status,
            source_excerpt=line,
            chapter=chapter_number,
            volume="第一卷",
            confidence=confidence,
            derived_from="manuscript.practice_usage_candidate",
            node_status="derived",
            source_authority=source_authority,
        )
        if visible_to_public:
            for location in locations or [chapter_node]:
                builder.add_edge(
                    subject_id=practice["id"],
                    predicate="publicly_observed",
                    object_id=location["id"],
                    source_path=source_path,
                    source_field=source_field,
                    canon_layer="draft_continuity",
                    status=status,
                    source_excerpt=line,
                    chapter=chapter_number,
                    volume="第一卷",
                    confidence=max(0.38, confidence - 0.08),
                    derived_from="manuscript.public_practice_candidate",
                    node_status="derived",
                    source_authority=source_authority,
                )

    objects: list[dict[str, Any]] = []
    for match in MANUSCRIPT_OBJECT_PATTERN.finditer(line):
        object_name = normalize_object_label(match.group("object"))
        if not object_label_is_valid(object_name):
            continue
        if not object_match_is_informative(line, match.start("object"), match.end("object"), object_name):
            continue
        object_publicly_visible = visible_to_public and marker_near_position(
            line,
            match.start("object"),
            PUBLIC_VISIBILITY_MARKERS,
        )
        obj = ensure_manuscript_object(
            builder,
            name=object_name,
            aliases=[],
            source_path=source_path,
            source_field=source_field,
            source_excerpt=line,
            status=status,
            source_authority=source_authority,
            confidence=confidence,
        )
        if obj["id"] not in {item["id"] for item in objects}:
            objects.append(obj)
        builder.add_edge(
            subject_id=obj["id"],
            predicate="appears_in_chapter",
            object_id=chapter_node["id"],
            source_path=source_path,
            source_field=source_field,
            canon_layer="draft_continuity",
            status=status,
            source_excerpt=line,
            chapter=chapter_number,
            volume="第一卷",
            confidence=confidence,
            derived_from="manuscript.object_appearance_candidate",
            node_status="derived",
            source_authority=source_authority,
        )
        for practice, practice_position in practices:
            practice_close_to_object = abs(match.start("object") - practice_position) <= 80
            delivery_close_to_object = marker_near_position(line, match.start("object"), DELIVERY_MARKERS, window=60)
            if not practice_close_to_object and not delivery_close_to_object:
                continue
            builder.add_edge(
                subject_id=obj["id"],
                predicate="depends_on",
                object_id=practice["id"],
                source_path=source_path,
                source_field=source_field,
                canon_layer="draft_continuity",
                status=status,
                source_excerpt=line,
                chapter=chapter_number,
                volume="第一卷",
                confidence=max(0.36, confidence - 0.12),
                derived_from="manuscript.object_practice_candidate",
                node_status="derived",
                source_authority=source_authority,
            )
        if object_publicly_visible:
            for location in locations or [chapter_node]:
                builder.add_edge(
                    subject_id=obj["id"],
                    predicate="publicly_observed",
                    object_id=location["id"],
                    source_path=source_path,
                    source_field=source_field,
                    canon_layer="draft_continuity",
                    status=status,
                    source_excerpt=line,
                    chapter=chapter_number,
                    volume="第一卷",
                    confidence=max(0.34, confidence - 0.14),
                    derived_from="manuscript.public_object_candidate",
                    node_status="derived",
                    source_authority=source_authority,
                )

    if has_delivery:
        for obj in objects:
            for recipient in recipients:
                if not recipient_explicitly_targeted(line, recipient):
                    continue
                builder.add_edge(
                    subject_id=obj["id"],
                    predicate="delivered_to",
                    object_id=recipient["id"],
                    source_path=source_path,
                    source_field=source_field,
                    canon_layer="draft_continuity",
                    status=status,
                    source_excerpt=line,
                    chapter=chapter_number,
                    volume="第一卷",
                    confidence=max(0.4, confidence - 0.04),
                    derived_from="manuscript.object_delivery_candidate",
                    node_status="derived",
                    source_authority=source_authority,
                )
            for location in locations:
                if not location_explicitly_targeted(line, location):
                    continue
                builder.add_edge(
                    subject_id=obj["id"],
                    predicate="delivered_to",
                    object_id=location["id"],
                    source_path=source_path,
                    source_field=source_field,
                    canon_layer="draft_continuity",
                    status=status,
                    source_excerpt=line,
                    chapter=chapter_number,
                    volume="第一卷",
                    confidence=max(0.34, confidence - 0.14),
                    derived_from="manuscript.object_delivery_location_candidate",
                    node_status="derived",
                    source_authority=source_authority,
                )


def build_manuscript_candidates(
    builder: StoryGraphBuilder,
    config: dict[str, Any],
    *,
    states: set[str] | None = None,
) -> None:
    registry = load_manuscript_status_registry(config)
    for index, entry in enumerate(registry.get("files", [])):
        if not isinstance(entry, dict) or entry.get("graph_policy") == "ignore":
            continue
        state = manuscript_status(entry)
        if states is not None and state not in states:
            continue
        if state not in {"accepted_manuscript", "working_draft"}:
            continue
        path = ROOT / normalize_path(entry.get("path", ""))
        if not path.exists() or path.suffix.lower() != ".md":
            continue
        text = path.read_text(encoding="utf-8-sig")
        chapter_number = entry.get("chapter") or chapter_number_from_path(path)
        status = MANUSCRIPT_STATE_TO_STATUS.get(state, "current_draft")
        source_authority = MANUSCRIPT_STATE_TO_AUTHORITY.get(state, "working_draft")
        confidence = float(entry.get("confidence", MANUSCRIPT_STATE_TO_CONFIDENCE.get(state, 0.56)))
        chapter_node = builder.ensure_chapter_node(
            int(chapter_number) if chapter_number else index + 1,
            title=entry.get("title") or markdown_title(path, text),
            source_path=path,
            source_field="document",
            canon_layer="draft_continuity",
            status=status,
            node_status="confirmed" if state == "accepted_manuscript" else "derived",
            confidence=confidence,
            source_authority=source_authority,
        )
        for line_number, line in enumerate(text.splitlines(), 1):
            stripped = line.strip()
            if not stripped or stripped.startswith(">"):
                continue
            source_field = f"line[{line_number}]"
            for match in FAMILY_RELATION_PATTERN.finditer(stripped):
                add_manuscript_family_candidate(
                    builder,
                    owner_label=match.group("owner"),
                    relation=match.group("relation"),
                    source_path=path,
                    source_field=source_field,
                    line=stripped,
                    chapter_node=chapter_node,
                    chapter_number=int(chapter_number) if chapter_number else None,
                    status=status,
                    source_authority=source_authority,
                    confidence=confidence,
                )
            add_manuscript_logistics_candidates(
                builder,
                line=stripped,
                source_path=path,
                source_field=source_field,
                chapter_node=chapter_node,
                chapter_number=int(chapter_number) if chapter_number else None,
                status=status,
                source_authority=source_authority,
                confidence=confidence,
            )
            for target in builder.mentioned_nodes(stripped, exclude_ids={chapter_node["id"]}):
                if target.get("source_authority") == "superseded":
                    continue
                builder.add_edge(
                    subject_id=chapter_node["id"],
                    predicate="source_mentions",
                    object_id=target["id"],
                    source_path=path,
                    source_field=source_field,
                    canon_layer="draft_continuity",
                    status=status,
                    source_excerpt=stripped,
                    chapter=int(chapter_number) if chapter_number else None,
                    volume="第一卷",
                    confidence=max(0.36, confidence - 0.08),
                    derived_from="manuscript.entity_mention_candidate",
                    node_status="derived",
                    source_authority=source_authority,
                )


def build() -> dict[str, Any]:
    config = load_json(CONFIG_PATH)
    source_paths = graph_source_files(config)
    builder = StoryGraphBuilder(source_registry=load_source_registry())

    build_entities(builder)
    build_character_cards(builder)
    build_factions(builder)
    build_glossary(builder)
    build_wiki_pages(builder, config)
    build_chapter_plans(builder)
    build_timeline(builder)
    build_timeline_positions(builder)
    build_knowledge_boundaries(builder)
    build_foreshadowing(builder)
    build_info_debts(builder)
    build_manuscript_candidates(builder, config, states={"accepted_manuscript"})

    base_node_ids = set(builder.nodes)
    base_edge_ids = set(builder.edges)
    candidate_builder = copy.deepcopy(builder)
    build_manuscript_candidates(candidate_builder, config, states={"working_draft"})
    candidate_nodes = sorted(
        [
            node
            for node_id, node in candidate_builder.nodes.items()
            if node_id not in base_node_ids and node.get("source_authority") == "working_draft"
        ],
        key=lambda item: (item.get("source_path", ""), item.get("source_field", ""), item.get("type", ""), item.get("name", "")),
    )
    candidate_edges = sorted(
        [
            edge
            for edge_id, edge in candidate_builder.edges.items()
            if edge_id not in base_edge_ids and edge.get("source_authority") == "working_draft"
        ],
        key=lambda item: (
            item.get("source_path", ""),
            item.get("source_field", ""),
            item.get("predicate", ""),
            item.get("subject_name", ""),
            item.get("object_name", ""),
        ),
    )

    nodes = sorted(builder.nodes.values(), key=lambda item: (item["type"], item["id"]))
    edges = sorted(
        builder.edges.values(),
        key=lambda item: (
            item["subject_type"],
            item["subject"],
            item["predicate"],
            item["object_type"],
            item["object"],
            item["source_path"],
            item["source_field"],
        ),
    )

    nodes_output = ROOT / config.get("story_graph_nodes_output", DEFAULT_NODES_OUTPUT)
    edges_output = ROOT / config.get("story_graph_edges_output", DEFAULT_EDGES_OUTPUT)
    candidates_output = ROOT / config.get("manuscript_relation_candidates_output", DEFAULT_CANDIDATES_OUTPUT)
    nodes_output.parent.mkdir(parents=True, exist_ok=True)
    edges_output.parent.mkdir(parents=True, exist_ok=True)
    candidates_output.parent.mkdir(parents=True, exist_ok=True)
    nodes_output.write_text(
        "\n".join(json.dumps(item, ensure_ascii=False, sort_keys=True) for item in nodes) + "\n",
        encoding="utf-8-sig",
    )
    edges_output.write_text(
        "\n".join(json.dumps(item, ensure_ascii=False, sort_keys=True) for item in edges) + "\n",
        encoding="utf-8-sig",
    )
    candidate_records = [
        {"record_type": "node", **item}
        for item in candidate_nodes
    ] + [
        {"record_type": "edge", **item}
        for item in candidate_edges
    ]
    candidates_output.write_text(
        "\n".join(json.dumps(item, ensure_ascii=False, sort_keys=True) for item in candidate_records)
        + ("\n" if candidate_records else ""),
        encoding="utf-8-sig",
    )
    source_fingerprint = tool_utils.source_fingerprint(source_paths)
    tool_utils.write_cache_meta(
        nodes_output,
        source_paths=source_paths,
        tool_paths=tool_utils.iter_tool_files(),
        extra={"secondary_outputs": [rel(edges_output), rel(candidates_output)]},
    )

    stats = {
        "nodes": len(nodes),
        "edges": len(edges),
        "nodes_by_type": {},
        "nodes_by_status": {},
        "nodes_by_authority": {},
        "edges_by_predicate": {},
        "edges_by_status": {},
        "edges_by_authority": {},
        "manuscript_candidate_nodes": len(candidate_nodes),
        "manuscript_candidate_edges": len(candidate_edges),
    }
    for node in nodes:
        stats["nodes_by_type"][node["type"]] = stats["nodes_by_type"].get(node["type"], 0) + 1
        stats["nodes_by_status"][node["node_status"]] = stats["nodes_by_status"].get(node["node_status"], 0) + 1
        authority = node.get("source_authority", "derived_candidate")
        stats["nodes_by_authority"][authority] = stats["nodes_by_authority"].get(authority, 0) + 1
    for edge in edges:
        stats["edges_by_predicate"][edge["predicate"]] = stats["edges_by_predicate"].get(edge["predicate"], 0) + 1
        stats["edges_by_status"][edge["canon_status"]] = stats["edges_by_status"].get(edge["canon_status"], 0) + 1
        authority = edge.get("source_authority", "derived_candidate")
        stats["edges_by_authority"][authority] = stats["edges_by_authority"].get(authority, 0) + 1

    return {
        "schema_version": "0.1",
        "built_at": datetime.now().isoformat(timespec="seconds"),
        "root": str(ROOT),
        "truth_boundary": "Derived story graph cache. Rebuild from Markdown/JSON/YAML source files; do not edit by hand. Working-draft manuscript extractions are isolated in the candidate cache.",
        "source_fingerprint": source_fingerprint,
        "tool_fingerprint": tool_utils.tool_fingerprint(),
        "nodes_output": rel(nodes_output),
        "edges_output": rel(edges_output),
        "manuscript_candidates_output": rel(candidates_output),
        "nodes": nodes,
        "edges": edges,
        "manuscript_candidate_nodes": candidate_nodes,
        "manuscript_candidate_edges": candidate_edges,
        "stats": stats,
    }


def load_or_build(config: dict[str, Any] | None = None) -> dict[str, Any]:
    config = config or load_json(CONFIG_PATH)
    nodes_output = ROOT / config.get("story_graph_nodes_output", DEFAULT_NODES_OUTPUT)
    edges_output = ROOT / config.get("story_graph_edges_output", DEFAULT_EDGES_OUTPUT)
    candidates_output = ROOT / config.get("manuscript_relation_candidates_output", DEFAULT_CANDIDATES_OUTPUT)
    if (
        nodes_output.exists()
        and edges_output.exists()
        and candidates_output.exists()
        and tool_utils.cache_meta_is_fresh(nodes_output, graph_source_files(config), tool_paths=tool_utils.iter_tool_files())
    ):
        meta = tool_utils.read_cache_meta(nodes_output) or {}
        return {
            "schema_version": "0.1",
            "built_at": meta.get("built_at", "unknown"),
            "source_fingerprint": meta.get("source_fingerprint"),
            "tool_fingerprint": meta.get("tool_fingerprint"),
            "nodes_output": rel(nodes_output),
            "edges_output": rel(edges_output),
            "manuscript_candidates_output": rel(candidates_output),
        }
    return build()


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the derived story-world relationship graph.")
    parser.add_argument("--json", action="store_true", help="Print build stats as JSON.")
    args = parser.parse_args()
    result = build()
    if args.json:
        print(json.dumps({k: v for k, v in result.items() if k not in {"nodes", "edges"}}, ensure_ascii=False, indent=2))
    else:
        print(
            "story graph: "
            f"{result['stats']['nodes']} nodes, {result['stats']['edges']} edges; "
            f"{result['stats']['manuscript_candidate_nodes']} candidate nodes, "
            f"{result['stats']['manuscript_candidate_edges']} candidate edges -> "
            f"{result['nodes_output']}; {result['edges_output']}; {result['manuscript_candidates_output']}"
        )


if __name__ == "__main__":
    main()
