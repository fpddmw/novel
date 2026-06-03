from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = Path(__file__).with_name("config.json")
DEFAULT_GLOB = "第一卷/正文/*.md"

DEFAULT_REPORT_MD = ROOT / "novel_assistant/reports/detail_accountability/last_detail_accountability.md"
DEFAULT_REPORT_JSON = ROOT / "novel_assistant/reports/detail_accountability/last_detail_accountability.json"
DEFAULT_HANDOFF_JSON = ROOT / "novel_assistant/reports/detail_accountability/detail_support_questions.json"

TEXT_SUFFIXES = {
    "日",
    "节",
    "线",
    "斜线",
    "痕",
    "斜痕",
    "印",
    "火漆",
    "符号",
    "标记",
    "记号",
    "徽记",
    "图案",
    "仪式",
    "习俗",
    "制度",
    "规矩",
    "敕令",
    "法令",
    "禁令",
    "告示",
    "文书",
    "图章",
    "封印",
    "药剂",
    "包裹",
    "信封",
    "路条",
    "通行证",
    "驿站",
    "邮班",
    "邮车",
    "邮差",
    "商队",
    "工会",
    "行会",
    "法阵",
    "法术",
    "名单",
    "口令",
    "暗号",
    "誓言",
    "祷文",
    "账本",
    "登记簿",
    "钥匙",
    "左轮",
    "枪",
    "武器",
    "书摊",
    "传奇",
}

PLACE_OR_INSTITUTION_SUFFIXES = {
    "镇",
    "村",
    "桥",
    "馆",
    "局",
    "府",
    "庭",
    "院",
    "堡",
    "教派",
    "教区",
    "侯爵领",
    "商会",
}

SIGNIFICANCE_CUES = {
    "异常",
    "陌生",
    "刻意",
    "从未",
    "第一次",
    "唯一",
    "只在",
    "秘密",
    "禁忌",
    "传说",
    "古老",
    "代价",
    "规矩",
    "习俗",
    "仪式",
    "记号",
    "标记",
    "符号",
    "火漆",
    "封印",
    "暗号",
    "口令",
    "代表",
    "意味着",
    "选择",
    "不归",
    "不该",
    "不能",
    "必须",
}

NAMING_CUES = {
    "称为",
    "称作",
    "叫作",
    "叫做",
    "名为",
    "所谓",
    "代号",
    "外号",
    "被称为",
    "被称作",
}

MECHANISM_CUES = {
    "来源",
    "来自",
    "用于",
    "用来",
    "使用",
    "识别",
    "承认",
    "维护",
    "支付",
    "负责",
    "成本",
    "代价",
    "后果",
    "兑现",
    "解释",
    "规则",
    "流程",
    "仪式",
    "习惯",
    "制度",
    "谁",
    "何时",
    "哪里",
    "为什么",
    "因为",
    "为了",
    "会导致",
    "历史",
    "参照",
    "材料",
    "物质",
    "社会",
    "后续",
}

STOP_PREFIXES = {
    "这个",
    "那个",
    "一种",
    "某个",
    "所有",
    "每个",
    "什么",
    "不是",
    "没有",
    "因为",
    "但是",
    "如果",
    "最后",
    "今天",
    "明天",
    "上午",
    "下午",
}

STOP_PHRASES = {
    "第一章",
    "第二章",
    "第三章",
    "第四章",
    "第五章",
    "第六章",
    "第七章",
    "第八章",
    "第九章",
    "第十章",
    "第十一章",
    "这个世界",
    "那个孩子",
    "这个现实",
    "所有声音",
    "最后一点",
    "当前写作",
    "自然语言",
    "节日",
    "记号",
    "火漆",
    "信封",
    "药剂",
    "包裹",
}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def normalize_space(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def compact_snippet(text: str, limit: int = 180) -> str:
    text = normalize_space(text)
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def path_from_arg(value: str) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    return ROOT / path


def resolve_output(value: str | None, default: Path) -> Path:
    if not value:
        return default
    path = Path(value)
    if not path.is_absolute():
        path = ROOT / path
    return path


def iter_input_files(inputs: list[str]) -> list[Path]:
    if not inputs:
        return sorted(ROOT.glob(DEFAULT_GLOB))
    files: list[Path] = []
    seen: set[Path] = set()
    for item in inputs:
        if any(token in item for token in "*?[]"):
            matches = ROOT.glob(item)
        else:
            path = path_from_arg(item)
            if path.is_dir():
                matches = path.rglob("*.md")
            else:
                matches = [path]
        for path in matches:
            if path.is_file() and path.suffix.lower() in {".md", ".txt"}:
                resolved = path.resolve()
                if resolved not in seen:
                    seen.add(resolved)
                    files.append(path)
    return sorted(files, key=lambda path: path.as_posix())


def suffix_pattern(suffixes: set[str]) -> str:
    escaped = sorted((re.escape(item) for item in suffixes), key=len, reverse=True)
    return "(?:" + "|".join(escaped) + ")"


SPECIAL_NOUN_RE = re.compile(
    rf"[\u4e00-\u9fffA-Za-z0-9路]{{2,18}}{suffix_pattern(TEXT_SUFFIXES)}(?![\u4e00-\u9fffA-Za-z0-9路])"
)

INSTITUTION_RE = re.compile(
    rf"[\u4e00-\u9fffA-Za-z0-9路]{{2,18}}{suffix_pattern(PLACE_OR_INSTITUTION_SUFFIXES)}(?![\u4e00-\u9fffA-Za-z0-9路])"
)

COMPACT_OBJECT_RE = re.compile(
    r"(?:深蓝|漆黑|赤红|银白|暗红|陌生|异常|古老|细小|刻意)[\u4e00-\u9fffA-Za-z0-9路]{0,10}"
    r"(?:火漆|斜痕|斜线|标记|图案|徽记|包裹|药剂|左轮|武器|印记|封印)"
    r"(?=[的上边缘一角，,。！？；;：:\s]|$)"
)

INLINE_DAY_TERM_RE = re.compile(
    r"([\u4e00-\u9fffA-Za-z0-9路]{2,10}日)(?=(?:当天|那天|这天)|[的对是，在，,。！？；;：:\s]|$)"
)

NAMED_CONTEXT_RE = re.compile(
    rf"(?:{suffix_pattern(NAMING_CUES)})[：:、\s]*[“\"《]?([\u4e00-\u9fffA-Za-z0-9路]{{2,18}})[”\"》]?"
)

QUOTED_RE = re.compile(r"[“\"《]([^”\"》\n。！？]{2,18})[”\"》]")


def clean_phrase(phrase: str) -> str:
    phrase = phrase.strip(" \t\r\n，。！？；;：:\"“”‘’《》（）()[]【】")
    for marker in (
        "停在",
        "印着",
        "刻着",
        "缝着",
        "画着",
        "写着",
        "所谓",
        "称为",
        "称作",
        "叫作",
        "叫做",
        "名为",
        "见过",
        "听见",
        "看见",
        "负责",
        "会把",
        "有",
    ):
        if marker in phrase:
            right = phrase.rsplit(marker, 1)[-1]
            if len(right) >= 2:
                phrase = right
    phrase = re.sub(
        r"^(?:这个|那个|这道|那道|这一|那一|一道|一条|一枚|一小|一只|一个|一点|很细的|细小的|很小的|小得不能再小的)+",
        "",
        phrase,
    )
    phrase = re.sub(r"^[的一是在有了和也就都而又把被让给到从向与只]+", "", phrase)
    phrase = re.sub(r"[的一是了呢吧啊吗么]+$", "", phrase)
    return phrase.strip()


def useful_phrase(phrase: str) -> bool:
    phrase = clean_phrase(phrase)
    if len(phrase) < 2 or len(phrase) > 18:
        return False
    if phrase in STOP_PHRASES:
        return False
    if any(token in phrase for token in ("不算", "一点", "一会", "偶尔会", "大概会", "等待会", "隔着", "指节")):
        return False
    if any(phrase.startswith(prefix) for prefix in STOP_PREFIXES):
        return False
    if phrase.count("的") >= 2:
        return False
    if re.fullmatch(r"[0-9一二三四五六七八九十百千万]+", phrase):
        return False
    if phrase.endswith(("时候", "地方", "东西", "声音", "一点", "一个", "一眼", "一样", "起来")):
        return False
    return True


def classify_phrase(phrase: str, line: str, source: str) -> set[str]:
    signals: set[str] = set()
    if source == "named_context":
        signals.add("named_or_defined")
    if source == "quoted":
        signals.add("quoted_or_title_like")
    if any(phrase.endswith(suffix) for suffix in ("痕", "印", "火漆", "符号", "标记", "记号", "徽记", "图案", "封印")):
        signals.add("mark_or_symbol")
    if any(phrase.endswith(suffix) for suffix in ("日", "节", "仪式", "习俗", "制度", "规矩", "邮班", "邮车", "驿站", "工会", "行会")):
        signals.add("custom_or_institution")
    if any(phrase.endswith(suffix) for suffix in ("药剂", "包裹", "信封", "通行证", "文书", "图章", "账本", "登记簿", "钥匙", "左轮", "枪", "武器", "书摊", "传奇")):
        signals.add("object_or_document")
    if any(phrase.endswith(suffix) for suffix in PLACE_OR_INSTITUTION_SUFFIXES):
        signals.add("place_or_institution")
    if any(cue in line for cue in SIGNIFICANCE_CUES):
        signals.add("significance_cue")
    return signals


def extract_line_candidates(line: str) -> list[tuple[str, set[str]]]:
    items: list[tuple[str, set[str]]] = []

    for match in NAMED_CONTEXT_RE.finditer(line):
        phrase = clean_phrase(match.group(1))
        if useful_phrase(phrase):
            items.append((phrase, classify_phrase(phrase, line, "named_context")))

    for match in SPECIAL_NOUN_RE.finditer(line):
        phrase = clean_phrase(match.group(0))
        if useful_phrase(phrase):
            items.append((phrase, classify_phrase(phrase, line, "special_noun")))

    for match in COMPACT_OBJECT_RE.finditer(line):
        phrase = clean_phrase(match.group(0))
        if useful_phrase(phrase):
            items.append((phrase, classify_phrase(phrase, line, "special_noun")))

    for match in INLINE_DAY_TERM_RE.finditer(line):
        phrase = clean_phrase(match.group(1))
        if useful_phrase(phrase):
            items.append((phrase, classify_phrase(phrase, line, "special_noun")))

    for match in INSTITUTION_RE.finditer(line):
        phrase = clean_phrase(match.group(0))
        if useful_phrase(phrase):
            items.append((phrase, classify_phrase(phrase, line, "institution")))

    for match in QUOTED_RE.finditer(line):
        before = line[max(0, match.start() - 18): match.start()]
        after = line[match.end(): match.end() + 18]
        context = before + after
        if not any(cue in context for cue in NAMING_CUES | SIGNIFICANCE_CUES):
            continue
        phrase = clean_phrase(match.group(1))
        if useful_phrase(phrase):
            items.append((phrase, classify_phrase(phrase, line, "quoted")))

    deduped: dict[str, set[str]] = {}
    for phrase, signals in items:
        deduped.setdefault(phrase, set()).update(signals)
    return sorted(deduped.items(), key=lambda item: item[0])


def collect_candidates(inputs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_phrase: dict[str, dict[str, Any]] = {}
    for source in inputs:
        path = source["path"]
        lines = source["text"].splitlines()
        total = max(1, len(lines))
        for line_no, line in enumerate(lines, start=1):
            for phrase, signals in extract_line_candidates(line):
                item = by_phrase.setdefault(
                    phrase,
                    {
                        "phrase": phrase,
                        "signals": set(),
                        "occurrences": [],
                    },
                )
                item["signals"].update(signals)
                item["occurrences"].append(
                    {
                        "path": path,
                        "line": line_no,
                        "position_ratio": line_no / total,
                        "snippet": compact_snippet(line),
                    }
                )

    result: list[dict[str, Any]] = []
    for item in by_phrase.values():
        occurrences = item["occurrences"]
        signals = item["signals"]
        score = 1 + len(signals)
        if len(occurrences) >= 2:
            score += 2
        if len(occurrences) >= 4:
            score += 1
        if any(occ.get("position_ratio", 0) >= 0.86 for occ in occurrences):
            score += 2
        if {"mark_or_symbol", "custom_or_institution", "named_or_defined"} & signals:
            score += 2
        if "significance_cue" in signals:
            score += 1
        result.append(
            {
                "phrase": item["phrase"],
                "signals": sorted(signals),
                "occurrence_count": len(occurrences),
                "salience_score": score,
                "occurrences": occurrences[:8],
            }
        )
    return sorted(result, key=lambda item: (-item["salience_score"], item["phrase"]))


def flatten_entity_dictionary(config: dict[str, Any]) -> list[dict[str, Any]]:
    path = ROOT / config.get("entity_dictionary", "novel_assistant/knowledge_base/entities.json")
    if not path.exists():
        return []
    data = load_json(path)
    entities: list[dict[str, Any]] = []
    if isinstance(data, list):
        source_items = data
    else:
        source_items = []
        for group, items in data.items():
            if isinstance(items, list):
                for item in items:
                    if isinstance(item, dict):
                        item = dict(item)
                        item.setdefault("group", group)
                        source_items.append(item)
    for item in source_items:
        name = item.get("name") or item.get("title") or item.get("id")
        if not name:
            continue
        aliases = item.get("aliases") or []
        if isinstance(aliases, str):
            aliases = [aliases]
        entities.append({**item, "name": str(name), "aliases": [str(alias) for alias in aliases]})
    return entities


def load_wiki_index(config: dict[str, Any]) -> dict[str, Any]:
    output = ROOT / config.get("wiki_index_output", "novel_assistant/retrieval/index/wiki_pages.jsonl")
    links_output = ROOT / config.get("wiki_links_output", "novel_assistant/retrieval/index/wiki_links.jsonl")
    pages = []
    links = []
    if output.exists():
        pages = [json.loads(line) for line in output.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    if links_output.exists():
        links = [json.loads(line) for line in links_output.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    return {"pages": pages, "links": links}


def load_search_index(config: dict[str, Any]) -> dict[str, Any]:
    output = ROOT / config.get("index_output", "novel_assistant/retrieval/index/search_index.json")
    if output.exists():
        return load_json(output)
    return {"documents": [], "chunks": []}


def load_canon_relations(config: dict[str, Any]) -> dict[str, Any]:
    output = ROOT / config.get("canon_relations_json_output", "novel_assistant/retrieval/index/canon_assertions.json")
    if output.exists():
        return load_json(output)
    return {"assertions": []}


def assertion_text(assertion: dict[str, Any]) -> str:
    parts = [
        assertion.get("assertion", ""),
        assertion.get("canon_layer", ""),
        assertion.get("canon_status", ""),
        assertion.get("source_path", ""),
        assertion.get("subject", {}).get("name", ""),
    ]
    obj = assertion.get("object", {}).get("value")
    if isinstance(obj, (dict, list)):
        parts.append(json.dumps(obj, ensure_ascii=False, sort_keys=True))
    elif obj is not None:
        parts.append(str(obj))
    return "\n".join(part for part in parts if part)


def wiki_page_text(page: dict[str, Any]) -> str:
    parts = [
        page.get("id", ""),
        page.get("title", ""),
        page.get("kind", ""),
        page.get("status", ""),
        page.get("scope", ""),
        page.get("summary", ""),
        page.get("text", ""),
    ]
    parts.extend(page.get("aliases", []))
    parts.extend(page.get("tags", []))
    return "\n".join(str(part) for part in parts if part)


def evidence_has_mechanism(text: str) -> bool:
    return any(cue in text for cue in MECHANISM_CUES)


def is_mechanism_support(item: dict[str, Any]) -> bool:
    if not item.get("has_mechanism"):
        return False
    field = str(item.get("field", ""))
    layer = str(item.get("layer", ""))
    scope = str(item.get("scope", ""))
    if item.get("kind") == "wiki":
        return field in {"world_reference", "mechanism", "world_rule", "institution", "custom", "practice", "artifact", "object"} or scope == "worldbuilding"
    if item.get("kind") == "canon_assertion":
        return layer in {"hard_setting", "terminology", "faction_definition", "relationship_baseline"}
    return item.get("kind") == "search_chunk"


def find_evidence(
    phrase: str,
    *,
    entity_dictionary: list[dict[str, Any]],
    wiki_index: dict[str, Any],
    search_index: dict[str, Any],
    canon_relations: dict[str, Any],
    current_paths: set[str],
) -> list[dict[str, Any]]:
    evidence: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()

    def add(item: dict[str, Any]) -> None:
        key = (
            str(item.get("kind") or ""),
            str(item.get("path") or "") + str(item.get("field") or "") + str(item.get("snippet") or ""),
        )
        if key in seen:
            return
        seen.add(key)
        evidence.append(item)

    for entity in entity_dictionary:
        if phrase == entity.get("name") or phrase in entity.get("aliases", []):
            add(
                {
                    "kind": "entity_dictionary",
                    "path": entity.get("path"),
                    "status": entity.get("status"),
                    "field": entity.get("group"),
                    "snippet": f"{entity.get('name')} / aliases: {'、'.join(entity.get('aliases', [])[:8])}",
                    "has_mechanism": False,
                }
            )

    for page in wiki_index.get("pages", []):
        text = wiki_page_text(page)
        if phrase not in text:
            continue
        add(
            {
                "kind": "wiki",
                "path": page.get("path"),
                "status": page.get("status"),
                "field": page.get("kind"),
                "scope": page.get("scope"),
                "snippet": compact_snippet(page.get("summary") or page.get("text", ""), 240),
                "has_mechanism": evidence_has_mechanism(text),
            }
        )

    for assertion in canon_relations.get("assertions", []):
        text = assertion_text(assertion)
        if phrase not in text:
            continue
        add(
            {
                "kind": "canon_assertion",
                "path": assertion.get("source_path"),
                "status": assertion.get("canon_status"),
                "field": assertion.get("source_field"),
                "layer": assertion.get("canon_layer"),
                "snippet": compact_snippet(assertion.get("assertion", ""), 260),
                "has_mechanism": evidence_has_mechanism(text),
            }
        )

    for chunk in search_index.get("chunks", []):
        path = chunk.get("path", "")
        if path in current_paths:
            continue
        text = "\n".join([chunk.get("title", ""), chunk.get("text", "")])
        if phrase not in text:
            continue
        tags = chunk.get("tags", [])
        add(
            {
                "kind": "search_chunk",
                "path": path,
                "status": next((tag for tag in tags if tag in {"stable", "current_draft", "outline_draft", "planned", "reference"}), "indexed_source"),
                "field": chunk.get("title", ""),
                "snippet": compact_snippet(chunk.get("text", ""), 240),
                "has_mechanism": evidence_has_mechanism(text),
            }
        )
        if len([item for item in evidence if item.get("kind") == "search_chunk"]) >= 3:
            break

    priority = {"wiki": 0, "canon_assertion": 1, "entity_dictionary": 2, "search_chunk": 3}
    return sorted(evidence, key=lambda item: (priority.get(item.get("kind", ""), 99), item.get("path", "")))[:8]


def support_level(evidence: list[dict[str, Any]]) -> str:
    if not evidence:
        return "thin"
    strong_statuses = {"stable", "current_draft", "reference"}
    if any(item.get("kind") in {"wiki", "canon_assertion"} and item.get("status") in strong_statuses and is_mechanism_support(item) for item in evidence):
        return "strong"
    if any(item.get("kind") in {"wiki", "canon_assertion"} and item.get("status") in strong_statuses for item in evidence):
        return "supported"
    if any(item.get("kind") in {"wiki", "canon_assertion", "entity_dictionary"} for item in evidence):
        return "partial"
    if any(item.get("kind") == "search_chunk" and item.get("status") in strong_statuses | {"planned", "outline_draft"} for item in evidence):
        return "partial"
    return "thin"


def handling_for(candidate: dict[str, Any]) -> str:
    level = candidate.get("support_level")
    score = int(candidate.get("salience_score", 0))
    signals = set(candidate.get("signals", []))
    if level == "strong":
        return "已有机制性支撑；写作时仍按来源状态和角色知识边界使用。"
    if level == "supported":
        return "已有正本或当前稿支撑，但机制证据偏薄；如果继续强化它的显著性，需要补清楚它如何被使用、识别、承担成本或产生后果。"
    if level == "partial":
        return "有名称或规划层支撑，但还不足以承受醒目写法；适合先补机制，或把它降成普通材料细节。"
    if score >= 7 or {"mark_or_symbol", "custom_or_institution", "named_or_defined"} & signals:
        return "高显著但缺少支撑；交付前应正式化、降调、替换或删除，不能只靠神秘感保留。"
    return "可作为待审候选；如果正文只轻触它，可以保留为普通质感，否则需要补存在理由。"


def support_questions_for(candidate: dict[str, Any]) -> list[str]:
    phrase = candidate["phrase"]
    signals = set(candidate.get("signals", []))
    questions: list[str] = []
    if "custom_or_institution" in signals:
        questions.append(f"{phrase}如果要成立，它在这个世界里由谁维护、依靠什么程序或物件被人识别、普通人会怎样接触到它？")
    if "mark_or_symbol" in signals:
        questions.append(f"{phrase}如果不是偶然纹理，它代表什么来源、权限、禁忌、身份或后续回收？谁能读懂，谁会误读？")
    if "object_or_document" in signals:
        questions.append(f"{phrase}作为物件或文书，谁制造、传递、保管、支付或检查它；它的重量、材料、印记或破损会造成什么页面后果？")
    if "place_or_institution" in signals:
        questions.append(f"{phrase}作为地点或机构，它和人物行动、消息流动、社会等级、收费或阻拦机制有什么关系？")
    if "named_or_defined" in signals:
        questions.append(f"{phrase}作为被命名的概念，它需要怎样的历史、世界观或剧情责任，才不会像临时添加的漂亮标签？")
    if not questions:
        questions.append(f"{phrase}在当前页面里吸引了读者注意；它是否需要来源、用途、代价、识别方式、误读空间或后续回收来支撑？")
    return questions


def workbench_question_for(candidate: dict[str, Any]) -> str | None:
    signals = set(candidate.get("signals", []))
    if not (signals & {"custom_or_institution", "object_or_document", "mark_or_symbol", "place_or_institution"}):
        return None
    phrase = candidate["phrase"]
    return f"围绕“{phrase}”这个高显著细节，寻找能支撑其存在的外部参照、内部世界机制、物质文化、社会机制或制度逻辑，并说明它适合怎样自然进入当前小说场景。"


def question_packet_for(candidate: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema_version": "0.1",
        "kind": "detail_support_question",
        "source_tool": "detail_accountability",
        "detail": candidate["phrase"],
        "support_state": candidate["support_level"],
        "salience_score": candidate["salience_score"],
        "signals": candidate["signals"],
        "source_occurrences": candidate["occurrences"][:3],
        "support_questions": support_questions_for(candidate),
        "workbench_question": workbench_question_for(candidate),
        "handoff_boundary": "给 agent 使用的可选准备材料。它不要求固定考证流程，不调用另一个 skill，也不是 canon。",
    }


def enrich_candidates(candidates: list[dict[str, Any]], config: dict[str, Any], current_paths: set[str]) -> list[dict[str, Any]]:
    entity_dictionary = flatten_entity_dictionary(config)
    wiki_index = load_wiki_index(config)
    search_index = load_search_index(config)
    canon_relations = load_canon_relations(config)
    enriched: list[dict[str, Any]] = []
    for candidate in candidates:
        evidence = find_evidence(
            candidate["phrase"],
            entity_dictionary=entity_dictionary,
            wiki_index=wiki_index,
            search_index=search_index,
            canon_relations=canon_relations,
            current_paths=current_paths,
        )
        item = dict(candidate)
        item["evidence"] = evidence
        item["support_level"] = support_level(evidence)
        item["handling"] = handling_for(item)
        item["question_packet"] = question_packet_for(item)
        enriched.append(item)
    return sorted(
        enriched,
        key=lambda item: (
            {"thin": 0, "partial": 1, "supported": 2, "strong": 3}.get(item["support_level"], 9),
            -item["salience_score"],
            item["phrase"],
        ),
    )


def render_markdown(report: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# 细节责任报告")
    lines.append("")
    lines.append(f"- Generated: {report['generated_at']}")
    lines.append(f"- Inputs: {', '.join(report['inputs']) if report['inputs'] else 'inline text'}")
    lines.append(f"- Candidates: {len(report['candidates'])}")
    lines.append("- 边界：临时创意支持报告；不是 canon，也不是检索正本。")
    lines.append("")
    lines.append("这份报告用于发现醒目但支撑不足的发明性细节。它不是禁用清单，而是帮助 agent 判断：这个细节是否需要被正式化、降调、替换或删除。")
    lines.append("")
    if not report["candidates"]:
        lines.append("当前阈值下没有高权重细节候选。")
        return "\n".join(lines) + "\n"

    grouped: dict[str, list[dict[str, Any]]] = {}
    for item in report["candidates"]:
        grouped.setdefault(item["support_level"], []).append(item)

    headings = {
        "thin": "需要支撑",
        "partial": "部分支撑",
        "supported": "已有支撑但机制偏薄",
        "strong": "已有机制性支撑",
    }
    for level in ("thin", "partial", "supported", "strong"):
        items = grouped.get(level, [])
        if not items:
            continue
        lines.append(f"## {headings[level]}")
        lines.append("")
        for item in items:
            packet = item["question_packet"]
            lines.append(f"### {item['phrase']}")
            lines.append("")
            lines.append(f"- 显著度：{item['salience_score']} | 出现次数：{item['occurrence_count']} | 信号：{', '.join(item['signals'])}")
            lines.append(f"- 处理方向：{item['handling']}")
            lines.append("- 支撑问题：")
            for question in packet["support_questions"][:3]:
                lines.append(f"  - {question}")
            if packet.get("workbench_question"):
                lines.append(f"- 可选参照工作台问题：{packet['workbench_question']}")
            lines.append("- 出现位置：")
            for occ in item["occurrences"][:3]:
                lines.append(f"  - `{occ['path']}:{occ['line']}` {occ['snippet']}")
            if item["evidence"]:
                lines.append("- 支撑证据：")
                for evidence in item["evidence"][:5]:
                    mechanism = "机制" if is_mechanism_support(evidence) else "名称/提及"
                    meta = []
                    for key in ("status", "layer", "scope", "field"):
                        if evidence.get(key):
                            meta.append(f"{key}={evidence[key]}")
                    meta_text = "; ".join(meta)
                    if meta_text:
                        meta_text = f" [{meta_text}; {mechanism}]"
                    else:
                        meta_text = f" [{mechanism}]"
                    lines.append(f"  - `{evidence.get('path')}`{meta_text}: {evidence.get('snippet')}")
            else:
                lines.append("- 支撑证据：被检查文本之外未找到。")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def build_report(inputs: list[dict[str, Any]], min_score: int) -> dict[str, Any]:
    config = load_json(CONFIG_PATH)
    current_paths = {source["path"] for source in inputs if source["path"] != "<inline>"}
    candidates = [item for item in collect_candidates(inputs) if item["salience_score"] >= min_score]
    candidates = enrich_candidates(candidates, config, current_paths)
    question_packets = [item["question_packet"] for item in candidates if item.get("question_packet")]
    return {
        "schema_version": "0.2",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "truth_boundary": "临时报告。没有作者明确确认，不要根据此输出修改 knowledge_base。",
        "interoperability_boundary": "Question packets 是给 agent 判断用的可选准备材料。它们不创建固定工作流，也不要求调用另一个工具。",
        "inputs": [source["path"] for source in inputs],
        "min_score": min_score,
        "candidates": candidates,
        "question_packets": question_packets,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan prose or notes for conspicuous details that need world support, downtoning, replacement, or removal.")
    parser.add_argument("paths", nargs="*", help="Optional Markdown files, directories, or glob patterns. Defaults to 第一卷/正文/*.md")
    parser.add_argument("--text", default=None, help="Inline text to scan instead of files.")
    parser.add_argument("--stdin", action="store_true", help="Read text from stdin.")
    parser.add_argument("--min-score", type=int, default=6, help="Minimum salience score to include.")
    parser.add_argument("--markdown", default=None, help="Markdown report path.")
    parser.add_argument("--json", default=None, help="JSON report path.")
    parser.add_argument("--handoff-json", default=None, help="Optional JSON output containing only detail support question packets.")
    parser.add_argument("--print-json", action="store_true", help="Print the JSON report to stdout.")
    args = parser.parse_args()

    inputs: list[dict[str, Any]] = []
    if args.stdin:
        inputs.append({"path": "<stdin>", "text": sys.stdin.read()})
    if args.text is not None:
        inputs.append({"path": "<inline>", "text": args.text})
    if not inputs:
        for path in iter_input_files(args.paths):
            inputs.append({"path": rel(path), "text": path.read_text(encoding="utf-8-sig")})

    report = build_report(inputs, args.min_score)
    markdown = render_markdown(report)

    config = load_json(CONFIG_PATH)
    md_default = ROOT / config.get("detail_accountability_markdown_output", str(DEFAULT_REPORT_MD.relative_to(ROOT)))
    json_default = ROOT / config.get("detail_accountability_json_output", str(DEFAULT_REPORT_JSON.relative_to(ROOT)))
    handoff_default = ROOT / config.get("detail_accountability_handoff_output", str(DEFAULT_HANDOFF_JSON.relative_to(ROOT)))

    md_path = resolve_output(args.markdown, md_default)
    json_path = resolve_output(args.json, json_default)
    handoff_path = resolve_output(args.handoff_json, handoff_default) if args.handoff_json is not None else None

    md_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text(markdown, encoding="utf-8-sig")
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8-sig")

    if handoff_path:
        handoff_path.parent.mkdir(parents=True, exist_ok=True)
        handoff_path.write_text(json.dumps(report["question_packets"], ensure_ascii=False, indent=2), encoding="utf-8-sig")

    if args.print_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"detail accountability -> {md_path} ({len(report['candidates'])} candidates)")
        if handoff_path:
            print(f"detail support questions -> {handoff_path}")


if __name__ == "__main__":
    main()
