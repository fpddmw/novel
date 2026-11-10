from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

import tool_utils


ROOT = tool_utils.ROOT
CONFIG_PATH = tool_utils.CONFIG_PATH

DEFAULT_JSONL_OUTPUT = "novel_assistant/retrieval/index/canon_assertions.jsonl"
DEFAULT_JSON_OUTPUT = "novel_assistant/retrieval/index/canon_assertions.json"
SOURCE_SECTION_LAYERS = {"hard_setting", "character_baseline", "faction_definition", "terminology"}
SOURCE_SECTION_MAX_CHARS = 720

CURRENT_DRAFT_STATUSES = {"draft", "正文已写", "正文工作稿", "背景正本", "seeded", "partially_paid", "paid"}
OUTLINE_STATUSES = {"outline_draft", "细纲草稿", "细纲与关键段落草稿", "draft_outline"}
PLANNED_STATUSES = {"planned", "规划", "占位稿"}


def load_json(path: Path) -> Any:
    return tool_utils.load_json(path)


def rel(path: Path) -> str:
    return tool_utils.rel(path)


def normalize_path(value: str) -> str:
    return tool_utils.normalize_path(value)


def write_json(path: Path, value: Any) -> None:
    tool_utils.write_json(path, value)


def relation_source_files(config: dict[str, Any]) -> list[Path]:
    return tool_utils.iter_config_source_files(config)


def stable_hash(*parts: Any) -> str:
    raw = "\u241f".join(str(part) for part in parts).encode("utf-8")
    return hashlib.sha1(raw).hexdigest()[:16]


def file_updated_at(path: Path) -> str:
    return datetime.fromtimestamp(path.stat().st_mtime).isoformat(timespec="seconds")


def canon_status(value: str | None, default: str = "stable") -> str:
    if not value:
        return default
    normalized = value.strip()
    if normalized == "deprecated":
        return "deprecated"
    if normalized == "current_draft":
        return "current_draft"
    if normalized == "outline_draft":
        return "outline_draft"
    if normalized in CURRENT_DRAFT_STATUSES:
        return "current_draft"
    if normalized in OUTLINE_STATUSES:
        return "outline_draft"
    if normalized in PLANNED_STATUSES:
        return "planned"
    if normalized in {"reference", "style_reference"}:
        return "reference"
    if normalized in {"pending", "待确认", "pending_confirmation"}:
        return "pending_confirmation"
    if normalized in {"temporary", "临时"}:
        return "temporary"
    if normalized in {"stable", "confirmed", "正本", "硬设定"}:
        return "stable"
    return default


def markdown_sections(text: str) -> list[dict[str, str]]:
    sections: list[dict[str, str]] = []
    current_title = "document"
    buffer: list[str] = []

    def flush() -> None:
        nonlocal buffer
        content = "\n".join(buffer).strip()
        if not content:
            buffer = []
            return
        clean = re.sub(r"\n{3,}", "\n\n", content)
        if len(clean) > SOURCE_SECTION_MAX_CHARS:
            cut = clean.rfind("\n", 0, SOURCE_SECTION_MAX_CHARS)
            if cut < SOURCE_SECTION_MAX_CHARS // 2:
                cut = SOURCE_SECTION_MAX_CHARS
            clean = clean[:cut].rstrip() + "\n..."
        sections.append({"title": current_title, "excerpt": clean})
        buffer = []

    for line in text.splitlines():
        heading = re.match(r"^(#{1,3})\s+(.+?)\s*$", line)
        chinese_heading = re.match(r"^([一二三四五六七八九十]+、\s*.+?)\s*$", line)
        numbered_heading = re.match(r"^(\d+[.、]\s+.+?)\s*$", line)
        bracket_heading = re.match(r"^(【.+?】)\s*$", line)
        if heading or chinese_heading or numbered_heading or bracket_heading:
            flush()
            current_title = (
                heading.group(2)
                if heading
                else (chinese_heading or numbered_heading or bracket_heading).group(1)
            )
            buffer.append(line)
            continue
        buffer.append(line)
    flush()
    return sections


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


def load_entity_lookup() -> tuple[dict[str, dict[str, str]], dict[str, dict[str, str]], list[dict[str, Any]]]:
    data = load_json(ROOT / "novel_assistant/knowledge_base/entities.json")
    by_id: dict[str, dict[str, str]] = {}
    by_name: dict[str, dict[str, str]] = {}
    flat: list[dict[str, Any]] = []
    for group in ("characters", "factions", "locations", "terms"):
        subject_type = group[:-1] if group.endswith("s") else group
        for item in data.get(group, []):
            item_id = item.get("id") or item.get("name")
            name = item.get("name", item_id)
            entry = {"id": item_id, "name": name, "type": subject_type}
            by_id[item_id] = entry
            by_name[name] = entry
            aliases = [name]
            for alias in item.get("aliases", []):
                by_name[alias] = entry
                aliases.append(alias)
            flat.append(
                {
                    "id": item_id,
                    "name": name,
                    "type": subject_type,
                    "group": group,
                    "aliases": [alias for alias in aliases if alias],
                    "tags": item.get("tags", []),
                }
            )
    return by_id, by_name, flat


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
            item_path = normalize_path(item.get("path", ""))
            if not item_path:
                continue
            registry[item_path] = {
                "registry_section": section,
                "type": item.get("type"),
                "trust": item.get("trust"),
                "canon_layer": item.get("canon_layer"),
                "canon_status": item.get("canon_status"),
                "index_policy": item.get("index_policy"),
                "record_status_policy": item.get("record_status_policy"),
            }
    return registry


def stringify_for_detection(value: Any) -> str:
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    if value is None:
        return ""
    return str(value)


def detect_entity_mentions(
    text: str,
    flat_entities: list[dict[str, Any]],
    *,
    exclude_subject_id: str | None = None,
) -> list[dict[str, str]]:
    hits: list[dict[str, str]] = []
    seen: set[str] = set()
    for entity in flat_entities:
        entity_id = entity.get("id", "")
        if entity_id == exclude_subject_id:
            continue
        for alias in entity.get("aliases", []):
            if alias and alias in text and entity_id not in seen:
                seen.add(entity_id)
                hits.append(
                    {
                        "id": entity_id,
                        "name": entity.get("name", entity_id),
                        "type": entity.get("type", "entity"),
                        "alias": alias,
                    }
                )
                break
    return hits


def subject_from_id(by_id: dict[str, dict[str, str]], subject_id: str, fallback_name: str, subject_type: str) -> dict[str, str]:
    item = by_id.get(subject_id)
    if item:
        return dict(item)
    return {"id": subject_id, "name": fallback_name, "type": subject_type}


def subject_from_name(by_name: dict[str, dict[str, str]], name: str, subject_type: str) -> dict[str, str]:
    clean = name.strip()
    item = by_name.get(clean)
    if not item:
        for separator in ("（", "(", "：", ":"):
            if separator in clean:
                item = by_name.get(clean.split(separator, 1)[0].strip())
                if item:
                    break
    if item:
        return dict(item)
    fallback_id = f"{subject_type}_{stable_hash(clean)[:8]}"
    return {"id": fallback_id, "name": clean, "type": subject_type}


class AssertionBuilder:
    def __init__(
        self,
        *,
        flat_entities: list[dict[str, Any]] | None = None,
        source_registry: dict[str, dict[str, Any]] | None = None,
    ) -> None:
        self.items: list[dict[str, Any]] = []
        self.flat_entities = flat_entities or []
        self.source_registry = source_registry or {}

    def add(
        self,
        *,
        subject: dict[str, str],
        predicate: str,
        object_value: Any,
        assertion: str,
        canon_layer: str,
        status: str,
        scope: dict[str, Any],
        source_path: Path,
        source_field: str,
        source_refs: list[str] | None = None,
        object_type: str = "text",
        object_subject: dict[str, str] | None = None,
        notes: str | None = None,
    ) -> None:
        if object_value is None or object_value == "":
            return
        source_rel = rel(source_path)
        source_meta = self.source_registry.get(source_rel)
        original_status = status
        original_layer = canon_layer
        status = tool_utils.cap_status_by_source(status, source_meta)
        canon_layer = tool_utils.layer_for_capped_status(canon_layer, status)
        detection_text = "\n".join(
            part
            for part in (assertion, predicate, stringify_for_detection(object_value))
            if part
        )
        item = {
            "id": "assert_" + stable_hash(source_rel, source_field, subject.get("id"), predicate, assertion),
            "record_type": "canon_assertion",
            "subject": subject,
            "predicate": predicate,
            "object": {"type": object_type, "value": object_value},
            "assertion": assertion,
            "canon_layer": canon_layer,
            "canon_status": status,
            "scope": scope,
            "source_path": source_rel,
            "source_field": source_field,
            "source_refs": [normalize_path(ref) for ref in (source_refs or [])],
            "updated_at": file_updated_at(source_path),
            "derived_from": "trusted_source_file",
        }
        object_entities = detect_entity_mentions(
            detection_text,
            self.flat_entities,
            exclude_subject_id=subject.get("id"),
        )
        if object_subject:
            item["object_subject"] = object_subject
            if object_subject.get("id") != subject.get("id") and not any(
                hit["id"] == object_subject.get("id") for hit in object_entities
            ):
                object_entities.append(
                    {
                        "id": object_subject.get("id", ""),
                        "name": object_subject.get("name", ""),
                        "type": object_subject.get("type", "entity"),
                        "alias": object_subject.get("name", ""),
                    }
                )
        if object_entities:
            item["object_entities"] = object_entities
        if source_meta:
            item["source_metadata"] = source_meta
        if status != original_status or canon_layer != original_layer:
            item["source_status_adjustment"] = {
                "from_status": original_status,
                "from_layer": original_layer,
                "to_status": status,
                "to_layer": canon_layer,
                "reason": "source_metadata_caps_strong_record_status",
            }
        if notes:
            item["notes"] = notes
        self.items.append(item)


def add_list_assertions(
    builder: AssertionBuilder,
    *,
    subject: dict[str, str],
    values: list[Any],
    predicate: str,
    canon_layer: str,
    status: str,
    scope: dict[str, Any],
    source_path: Path,
    source_field: str,
    source_refs: list[str] | None = None,
    label: str,
) -> None:
    for index, value in enumerate(values):
        if not isinstance(value, str):
            continue
        builder.add(
            subject=subject,
            predicate=predicate,
            object_value=value,
            assertion=f"{subject['name']}：{label}{value}",
            canon_layer=canon_layer,
            status=status,
            scope=scope,
            source_path=source_path,
            source_field=f"{source_field}[{index}]",
            source_refs=source_refs,
        )


def build_character_assertions(builder: AssertionBuilder, by_id: dict[str, dict[str, str]]) -> None:
    for path in sorted((ROOT / "novel_assistant/knowledge_base/characters").glob("*.json")):
        data = load_json(path)
        subject = subject_from_id(by_id, data.get("id", path.stem), data.get("name", path.stem), "character")
        refs = data.get("source_refs", [])
        scope = {"work": "西幻史诗", "applies_to": "project"}

        add_list_assertions(
            builder,
            subject=subject,
            values=data.get("aliases", []),
            predicate="has_alias",
            canon_layer="terminology",
            status="stable",
            scope=scope,
            source_path=path,
            source_field="aliases",
            source_refs=refs,
            label="alias: ",
        )

        builder.add(
            subject=subject,
            predicate="has_role",
            object_value=data.get("role"),
            assertion=f"{subject['name']}的稳定角色定位：{data.get('role')}",
            canon_layer="character_baseline",
            status="stable",
            scope=scope,
            source_path=path,
            source_field="role",
            source_refs=refs,
        )
        add_list_assertions(
            builder,
            subject=subject,
            values=data.get("core_traits", []),
            predicate="has_observable_tendency",
            canon_layer="character_baseline",
            status="stable",
            scope=scope,
            source_path=path,
            source_field="core_traits",
            source_refs=refs,
            label="长期可见倾向：",
        )
        add_list_assertions(
            builder,
            subject=subject,
            values=data.get("abilities_and_costs", []),
            predicate="has_capability_boundary",
            canon_layer="hard_setting",
            status="stable",
            scope=scope,
            source_path=path,
            source_field="abilities_and_costs",
            source_refs=refs,
            label="能力与代价：",
        )
        add_list_assertions(
            builder,
            subject=subject,
            values=data.get("scene_rules", []),
            predicate="has_scene_rule",
            canon_layer="character_baseline",
            status="stable",
            scope=scope,
            source_path=path,
            source_field="scene_rules",
            source_refs=refs,
            label="写作边界：",
        )
        voice = data.get("voice", {})
        if isinstance(voice, dict):
            for key, value in voice.items():
                builder.add(
                    subject=subject,
                    predicate=f"has_voice_{key}",
                    object_value=value,
                    assertion=f"{subject['name']}的声口倾向：{value}",
                    canon_layer="character_baseline",
                    status="stable",
                    scope=scope,
                    source_path=path,
                    source_field=f"voice.{key}",
                    source_refs=refs,
                )

        state = data.get("volume_01_state", {})
        if isinstance(state, dict):
            for key, value in state.items():
                value_text = str(value)
                state_status = volume_state_status(key, value)
                builder.add(
                    subject=subject,
                    predicate=f"has_volume_state_{key}",
                    object_value=value,
                    assertion=f"{subject['name']}第一卷状态：{value_text}",
                    canon_layer=layer_for_status(state_status),
                    status=state_status,
                    scope={"work": "西幻史诗", "volume": "第一卷"},
                    source_path=path,
                    source_field=f"volume_01_state.{key}",
                    source_refs=refs,
                    notes="Volume state can include manuscript continuity or planned route; check canon_status before treating it as a boundary.",
                )


def build_faction_assertions(builder: AssertionBuilder, by_id: dict[str, dict[str, str]]) -> None:
    path = ROOT / "novel_assistant/knowledge_base/factions/factions.json"
    if not path.exists():
        return
    data = load_json(path)
    for faction in data.get("factions", []):
        subject = subject_from_id(by_id, faction.get("id", faction.get("name", "")), faction.get("name", ""), "faction")
        refs = faction.get("source_refs", [])
        scope = {"work": "西幻史诗", "applies_to": "project"}
        add_list_assertions(
            builder,
            subject=subject,
            values=faction.get("aliases", []),
            predicate="has_alias",
            canon_layer="terminology",
            status="stable",
            scope=scope,
            source_path=path,
            source_field=f"factions.{subject['id']}.aliases",
            source_refs=refs,
            label="alias: ",
        )
        builder.add(
            subject=subject,
            predicate="has_faction_position",
            object_value=faction.get("position"),
            assertion=f"{subject['name']}的势力定位：{faction.get('position')}",
            canon_layer="faction_definition",
            status="stable",
            scope=scope,
            source_path=path,
            source_field=f"factions.{subject['id']}.position",
            source_refs=refs,
        )
        add_list_assertions(
            builder,
            subject=subject,
            values=faction.get("logic", []),
            predicate="has_faction_logic",
            canon_layer="faction_definition",
            status="stable",
            scope=scope,
            source_path=path,
            source_field=f"factions.{subject['id']}.logic",
            source_refs=refs,
            label="行动逻辑：",
        )
        add_list_assertions(
            builder,
            subject=subject,
            values=faction.get("volume_01_usage", []),
            predicate="has_planned_usage",
            canon_layer="plot_planning",
            status="planned",
            scope={"work": "西幻史诗", "volume": "第一卷"},
            source_path=path,
            source_field=f"factions.{subject['id']}.volume_01_usage",
            source_refs=refs,
            label="第一卷使用：",
        )


def build_glossary_assertions(builder: AssertionBuilder, by_name: dict[str, dict[str, str]]) -> None:
    path = ROOT / "novel_assistant/knowledge_base/glossary/glossary.json"
    if not path.exists():
        return
    data = load_json(path)
    for index, term in enumerate(data.get("terms", [])):
        name = term.get("term", "")
        subject = subject_from_name(by_name, name, "term")
        category = term.get("category", "")
        status = "planned" if category in {"plot_device", "artifact"} else "stable"
        layer = "plot_planning" if status == "planned" else "terminology"
        refs = term.get("source_refs", [])
        builder.add(
            subject=subject,
            predicate="defines_term",
            object_value=term.get("definition"),
            assertion=f"{name}：{term.get('definition')}",
            canon_layer=layer,
            status=status,
            scope={"work": "西幻史诗", "applies_to": "project"},
            source_path=path,
            source_field=f"terms[{index}].definition",
            source_refs=refs,
            object_type=category or "term_definition",
        )
        builder.add(
            subject=subject,
            predicate="has_usage_rule",
            object_value=term.get("usage_rule"),
            assertion=f"{name}的使用规则：{term.get('usage_rule')}",
            canon_layer=layer,
            status=status,
            scope={"work": "西幻史诗", "applies_to": "project"},
            source_path=path,
            source_field=f"terms[{index}].usage_rule",
            source_refs=refs,
        )


def build_timeline_assertions(builder: AssertionBuilder) -> None:
    path = ROOT / "novel_assistant/knowledge_base/timelines/volume_01.json"
    if not path.exists():
        return
    data = load_json(path)
    volume = data.get("volume", "第一卷")
    for item_index, item in enumerate(data.get("timeline", [])):
        status = canon_status(item.get("status"), "current_draft")
        layer = layer_for_status(status)
        label = item.get("label", "")
        subject = {"id": f"timeline_{stable_hash(volume, item.get('order'), label)[:8]}", "name": label, "type": "timeline_event"}
        builder.add(
            subject=subject,
            predicate="timeline_event",
            object_value=item.get("event"),
            assertion=f"{volume}{label}：{item.get('event')}",
            canon_layer=layer,
            status=status,
            scope={"work": "西幻史诗", "volume": volume, "order": item.get("order"), "label": label},
            source_path=path,
            source_field=f"timeline[{item_index}]",
            source_refs=item.get("source_refs", []),
        )


def build_chapter_plan_assertions(builder: AssertionBuilder) -> None:
    path = ROOT / "novel_assistant/knowledge_base/chapter_plans/volume_01.json"
    if not path.exists():
        return
    data = load_json(path)
    volume = data.get("volume", "第一卷")
    for chapter_index, chapter in enumerate(data.get("chapters", [])):
        status = canon_status(chapter.get("status"), "planned")
        layer = layer_for_status(status, "draft_continuity")
        chapter_id = f"chapter_{chapter.get('number')}"
        subject = {"id": chapter_id, "name": chapter.get("title", chapter_id), "type": "chapter"}
        scope = {"work": "西幻史诗", "volume": volume, "chapter": chapter.get("number"), "path": chapter.get("path")}
        for field, predicate, label in (
            ("function", "has_chapter_function", "章节功能"),
            ("hook", "has_chapter_hook", "章节钩子"),
            ("location", "has_chapter_location", "章节地点"),
        ):
            builder.add(
                subject=subject,
                predicate=predicate,
                object_value=chapter.get(field),
                assertion=f"{chapter.get('title')}的{label}：{chapter.get(field)}",
                canon_layer=layer,
                status=status,
                scope=scope,
                source_path=path,
                source_field=f"chapters[{chapter_index}].{field}",
                source_refs=[chapter.get("path")] if chapter.get("path") else [],
            )


def build_knowledge_boundary_assertions(builder: AssertionBuilder, by_name: dict[str, dict[str, str]]) -> None:
    path = ROOT / "novel_assistant/knowledge_base/knowledge_boundaries/volume_01.json"
    if not path.exists():
        return
    data = load_json(path)
    volume = data.get("scope", "volume_01")
    for chapter_index, chapter in enumerate(data.get("chapters", [])):
        status = canon_status(chapter.get("status"), "current_draft")
        layer = layer_for_status(status, "knowledge_boundary")
        for boundary_index, boundary in enumerate(chapter.get("boundary", [])):
            subject = subject_from_name(by_name, boundary.get("character", ""), "character")
            scope = {"work": "西幻史诗", "volume": volume, "chapter": chapter.get("chapter"), "title": chapter.get("title")}
            for field, predicate, label in (
                ("knows", "knows_at_position", "知道"),
                ("does_not_know", "does_not_know_at_position", "不知道"),
                ("misbelieves_or_underestimates", "misreads_at_position", "误判或低估"),
            ):
                for index, value in enumerate(boundary.get(field, [])):
                    builder.add(
                        subject=subject,
                        predicate=predicate,
                        object_value=value,
                        assertion=f"{subject['name']}在{chapter.get('title')}{label}：{value}",
                        canon_layer=layer,
                        status=status,
                        scope=scope,
                        source_path=path,
                        source_field=f"chapters[{chapter_index}].boundary[{boundary_index}].{field}[{index}]",
                        source_refs=[],
                    )


def build_timeline_position_assertions(builder: AssertionBuilder, by_name: dict[str, dict[str, str]]) -> None:
    path = ROOT / "novel_assistant/knowledge_base/timeline_positions/volume_01.json"
    if not path.exists():
        return
    data = load_json(path)
    volume = data.get("scope", "volume_01")
    for chapter_index, chapter in enumerate(data.get("chapters", [])):
        status = canon_status(chapter.get("status"), "current_draft")
        layer = layer_for_status(status, "draft_continuity")
        for position_index, position in enumerate(chapter.get("positions", [])):
            subject = subject_from_name(by_name, position.get("character", ""), "character")
            scope = {"work": "西幻史诗", "volume": volume, "chapter": chapter.get("chapter"), "title": chapter.get("title")}
            builder.add(
                subject=subject,
                predicate="located_at_position",
                object_value=position.get("where"),
                assertion=f"{subject['name']}在{chapter.get('title')}的位置：{position.get('where')}",
                canon_layer=layer,
                status=status,
                scope=scope,
                source_path=path,
                source_field=f"chapters[{chapter_index}].positions[{position_index}].where",
                source_refs=[],
            )
            for index, value in enumerate(position.get("relation_changes", [])):
                builder.add(
                    subject=subject,
                    predicate="has_relation_change",
                    object_value=value,
                    assertion=f"{subject['name']}在{chapter.get('title')}的关系变化：{value}",
                    canon_layer=layer,
                    status=status,
                    scope=scope,
                    source_path=path,
                    source_field=f"chapters[{chapter_index}].positions[{position_index}].relation_changes[{index}]",
                    source_refs=[],
                )


def build_voice_assertions(
    builder: AssertionBuilder,
    by_id: dict[str, dict[str, str]],
    by_name: dict[str, dict[str, str]],
) -> None:
    path = ROOT / "novel_assistant/knowledge_base/voice_library/characters.json"
    if not path.exists():
        return
    data = load_json(path)
    for character in data.get("characters", []):
        subject = subject_from_id(by_id, character.get("id", character.get("name", "")), character.get("name", ""), "character")
        refs = character.get("source_refs", [])
        scope = {"work": "西幻史诗", "applies_to": "project"}
        builder.add(
            subject=subject,
            predicate="has_voice_summary",
            object_value=character.get("voice_summary"),
            assertion=f"{subject['name']}的声口概括：{character.get('voice_summary')}",
            canon_layer="character_baseline",
            status="stable",
            scope=scope,
            source_path=path,
            source_field=f"characters.{subject['id']}.voice_summary",
            source_refs=refs,
        )
        add_list_assertions(
            builder,
            subject=subject,
            values=character.get("typical_reactions", []),
            predicate="has_typical_reaction",
            canon_layer="character_baseline",
            status="stable",
            scope=scope,
            source_path=path,
            source_field=f"characters.{subject['id']}.typical_reactions",
            source_refs=refs,
            label="典型反应：",
        )
        add_list_assertions(
            builder,
            subject=subject,
            values=character.get("avoid", []),
            predicate="has_voice_avoid_rule",
            canon_layer="character_baseline",
            status="stable",
            scope=scope,
            source_path=path,
            source_field=f"characters.{subject['id']}.avoid",
            source_refs=refs,
            label="声口禁区：",
        )
        for index, note in enumerate(character.get("interaction_notes", [])):
            if not isinstance(note, dict):
                continue
            with_name = note.get("with", "")
            pattern = note.get("pattern", "")
            object_subject = subject_from_name(by_name, with_name, "entity") if with_name else None
            builder.add(
                subject=subject,
                predicate="has_interaction_pattern",
                object_value={"with": with_name, "pattern": pattern},
                assertion=f"{subject['name']}与{with_name}的互动边界：{pattern}",
                canon_layer="relationship_baseline",
                status="stable",
                scope=scope,
                source_path=path,
                source_field=f"characters.{subject['id']}.interaction_notes[{index}]",
                source_refs=refs,
                object_type="relationship_pattern",
                object_subject=object_subject,
            )


def build_information_boundary_assertions(builder: AssertionBuilder) -> None:
    paths = [
        ROOT / "novel_assistant/knowledge_base/foreshadowing/volume_01.json",
        ROOT / "novel_assistant/knowledge_base/info_debts/volume_01.json",
    ]
    for path in paths:
        if not path.exists():
            continue
        data = load_json(path)
        records = data.get("threads") or data.get("items") or []
        for index, record in enumerate(records):
            status = canon_status(record.get("status"), "current_draft")
            if not record.get("status") and path.as_posix().endswith("foreshadowing/volume_01.json"):
                status = "current_draft" if index < 4 else "planned"
            layer = layer_for_status(status, "information_boundary")
            subject = {
                "id": record.get("id") or f"info_{stable_hash(path.name, index)[:8]}",
                "name": record.get("name", f"information boundary {index}"),
                "type": record.get("type", "information_boundary"),
            }
            for field, predicate, label in (
                ("introduced", "introduced_at", "引入"),
                ("meaning_known_to_reader", "reader_knows", "读者知道"),
                ("meaning_known_to_characters", "characters_know", "角色知道"),
                ("payoff", "has_payoff", "兑现"),
                ("risk", "has_information_risk", "风险"),
                ("reader_knows", "reader_knows", "读者知道"),
                ("expected_payoff", "has_payoff", "预计兑现"),
            ):
                value = record.get(field)
                if isinstance(value, dict):
                    value = json.dumps(value, ensure_ascii=False, sort_keys=True)
                builder.add(
                    subject=subject,
                    predicate=predicate,
                    object_value=value,
                    assertion=f"{subject['name']}的{label}：{value}",
                    canon_layer=layer,
                    status=status,
                    scope={"work": "西幻史诗", "volume": data.get("volume") or data.get("scope", "volume_01")},
                    source_path=path,
                    source_field=f"{'threads' if 'threads' in data else 'items'}[{index}].{field}",
                    source_refs=record.get("source_refs", []),
                )


def build_source_section_assertions(builder: AssertionBuilder) -> None:
    registry_path = ROOT / "novel_assistant/knowledge_base/sources.json"
    if not registry_path.exists():
        return
    registry = load_json(registry_path)
    for source_index, source in enumerate(registry.get("canonical_sources", [])):
        source_path_value = normalize_path(source.get("path", ""))
        if not source_path_value:
            continue
        layer = source.get("canon_layer", "")
        if layer not in SOURCE_SECTION_LAYERS:
            continue
        status = canon_status(source.get("canon_status"), "stable")
        if status in {"temporary", "pending_confirmation", "deprecated"}:
            continue
        if source.get("index_policy") and source.get("index_policy") != "trusted_source":
            continue
        path = ROOT / source_path_value
        if not path.exists() or path.suffix.lower() != ".md":
            continue

        text = path.read_text(encoding="utf-8-sig")
        for section_index, section in enumerate(markdown_sections(text)):
            excerpt = section["excerpt"].strip()
            if len(excerpt) < 80:
                continue
            title = section["title"]
            subject = {
                "id": "source_" + stable_hash(source_path_value, section_index, title)[:12],
                "name": title,
                "type": source.get("type", "source_section"),
            }
            builder.add(
                subject=subject,
                predicate="has_trusted_source_section",
                object_value={"title": title, "excerpt": excerpt},
                assertion=f"{title}（{source_path_value}）：{excerpt}",
                canon_layer=layer,
                status=status,
                scope={
                    "work": "西幻史诗",
                    "source_type": source.get("type"),
                    "source_index": source_index,
                    "section_index": section_index,
                },
                source_path=path,
                source_field=f"markdown_sections[{section_index}].{title}",
                source_refs=[source_path_value],
                object_type="source_section_excerpt",
                notes="Trusted-source section anchor. Use it to locate source evidence; read the source before treating a broad excerpt as a precise rule.",
            )


def build() -> dict[str, Any]:
    config = load_json(CONFIG_PATH)
    source_paths = relation_source_files(config)
    by_id, by_name, flat_entities = load_entity_lookup()
    source_registry = load_source_registry()
    builder = AssertionBuilder(flat_entities=flat_entities, source_registry=source_registry)

    build_character_assertions(builder, by_id)
    build_faction_assertions(builder, by_id)
    build_glossary_assertions(builder, by_name)
    build_timeline_assertions(builder)
    build_chapter_plan_assertions(builder)
    build_knowledge_boundary_assertions(builder, by_name)
    build_timeline_position_assertions(builder, by_name)
    build_voice_assertions(builder, by_id, by_name)
    build_information_boundary_assertions(builder)
    build_source_section_assertions(builder)

    assertions = sorted(
        builder.items,
        key=lambda item: (
            item["subject"]["type"],
            item["subject"]["id"],
            item["canon_status"],
            item["predicate"],
            item["source_path"],
            item["source_field"],
        ),
    )
    built = {
        "schema_version": "0.1",
        "built_at": datetime.now().isoformat(timespec="seconds"),
        "root": str(ROOT),
        "truth_boundary": "Derived relation layer. Rebuild from trusted Markdown/JSON/YAML sources; do not edit this file by hand.",
        "source_fingerprint": tool_utils.source_fingerprint(source_paths),
        "tool_fingerprint": tool_utils.tool_fingerprint(),
        "assertions": assertions,
        "stats": {
            "assertions": len(assertions),
            "by_status": {},
            "by_layer": {},
        },
    }
    for item in assertions:
        built["stats"]["by_status"][item["canon_status"]] = built["stats"]["by_status"].get(item["canon_status"], 0) + 1
        built["stats"]["by_layer"][item["canon_layer"]] = built["stats"]["by_layer"].get(item["canon_layer"], 0) + 1

    jsonl_output = ROOT / config.get("canon_relations_output", DEFAULT_JSONL_OUTPUT)
    json_output = ROOT / config.get("canon_relations_json_output", DEFAULT_JSON_OUTPUT)
    jsonl_output.parent.mkdir(parents=True, exist_ok=True)
    jsonl_output.write_text(
        "\n".join(json.dumps(item, ensure_ascii=False, sort_keys=True) for item in assertions) + "\n",
        encoding="utf-8-sig",
    )
    write_json(json_output, built)
    tool_utils.write_cache_meta(
        jsonl_output,
        source_paths=source_paths,
        tool_paths=tool_utils.iter_tool_files(),
        extra={"secondary_outputs": [rel(json_output)]},
    )
    return built


def load_or_build(config: dict[str, Any] | None = None) -> dict[str, Any]:
    config = config or load_json(CONFIG_PATH)
    output = ROOT / config.get("canon_relations_json_output", DEFAULT_JSON_OUTPUT)
    if output.exists():
        built = load_json(output)
        if tool_utils.cache_is_fresh(built, relation_source_files(config), tool_paths=tool_utils.iter_tool_files()):
            return built
    return build()


if __name__ == "__main__":
    result = build()
    config = load_json(CONFIG_PATH)
    output_path = ROOT / config.get("canon_relations_output", DEFAULT_JSONL_OUTPUT)
    print(f"canon assertions {result['stats']['assertions']} -> {output_path}")
