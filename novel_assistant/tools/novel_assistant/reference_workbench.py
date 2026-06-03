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

DEFAULT_REPORT = ROOT / "novel_assistant/reports/reference_workbench/last_reference_workbench.md"
DEFAULT_JSON = ROOT / "novel_assistant/reports/reference_workbench/last_reference_workbench.json"
DEFAULT_TEMPLATE = ROOT / "novel_assistant/reports/reference_workbench/source_notes.template.json"
DEFAULT_LEDGER = ROOT / "novel_assistant/reports/reference_workbench/current_source_ledger.json"

LEGACY_REPORT = ROOT / "novel_assistant/reports/historical_workbench/last_historical_workbench.md"
LEGACY_JSON = ROOT / "novel_assistant/reports/historical_workbench/last_historical_workbench.json"
LEGACY_TEMPLATE = ROOT / "novel_assistant/reports/historical_workbench/source_notes.template.json"
LEGACY_LEDGER = ROOT / "novel_assistant/reports/historical_workbench/current_source_ledger.json"

SOURCE_RELIABILITY = {"high": 3, "medium": 2, "low": 1, "unknown": 1}
SUPPORT_ROLES = {"external_reference", "project_canon", "project_draft", "design_premise", "unspecified"}
SUPPORT_ROLE_LABELS = {
    "external_reference": "外部参照",
    "project_canon": "项目正本",
    "project_draft": "当前草稿",
    "design_premise": "临时设计前提",
    "unspecified": "未标明",
}
SUPPORT_ROLE_BOUNDARIES = {
    "external_reference": "可提供历史、制度、技术或物质文化类比；不会自动成为世界规则。",
    "project_canon": "来自 Wiki、知识库或已确认设定，是当前判断中的强约束。",
    "project_draft": "来自当前正文或草稿连续性，可用于现稿判断，但正文重构时可以变化。",
    "design_premise": "来自本轮设计推演，只能作为候选机制；作者确认前不能当作正典。",
    "unspecified": "来源地位未标明；使用前应先判断它是外部参照、项目正本、草稿还是临时设计。",
}
PREFERRED_SOURCE_TYPES = {
    "academic",
    "university",
    "museum",
    "archive",
    "library",
    "primary",
    "encyclopedia",
    "paper",
    "standard",
    "official",
    "professional",
}

INTERNAL_CANON_TYPES = {"wiki", "canon", "knowledge_base", "knowledge", "setting", "glossary", "character", "faction"}
PROJECT_DRAFT_TYPES = {"manuscript", "draft", "current_draft", "accepted_manuscript", "chapter"}
DESIGN_PREMISE_TYPES = {"design", "premise", "brainstorm", "speculative", "hypothesis"}


LENSES: dict[str, dict[str, Any]] = {
    "history_material_culture": {
        "hints": ["历史", "文艺复兴", "中世纪", "近代", "史料", "物质文化", "习俗", "仪式", "封印", "火漆", "邮", "驿", "桥", "行会", "history", "historical"],
        "query_terms": ["history museum archive", "material culture social history", "primary source archive"],
        "questions": [
            "这个细节在现实参照中依靠什么制度、职业、物件或习惯维持",
            "普通人会在哪里看见它、误解它、利用它或被它排除",
            "哪些材料限制会影响它进入场景的方式",
        ],
        "source_types": [
            "博物馆、档案馆、图书馆、大学或高质量百科资料",
            "接近一手材料的目录、书信、账本、地图、物件页或制度记录",
            "社会史、物质文化史、交通史、制度史或职业史研究",
        ],
    },
    "modern_reality": {
        "hints": ["现代", "都市", "公司", "学校", "医院", "警方", "法院", "律师", "社交媒体", "平台", "手机", "银行", "current", "modern"],
        "query_terms": ["current practice official guidance", "professional procedure", "case study"],
        "questions": [
            "现实中的流程、机构、职业权限或平台规则如何约束这个场景",
            "信息、证据、费用、记录、身份验证或审批会怎样移动",
            "哪些细节会因地区、时间、行业或法规不同而变化",
        ],
        "source_types": [
            "官方机构、行业规范、专业协会、法院/医院/学校/平台公开说明",
            "可靠新闻、调查报道、行业报告或专业手册",
            "需要时查最新资料，因为现代制度和产品信息会过期",
        ],
    },
    "science_technology": {
        "hints": ["科幻", "未来", "飞船", "AI", "人工智能", "机器人", "基因", "量子", "能源", "太空", "殖民", "论文", "技术", "science", "technology", "future"],
        "query_terms": ["research paper engineering constraints", "technology roadmap", "failure modes"],
        "questions": [
            "这个设想依赖哪些科学原理、工程约束、材料限制或能源条件",
            "它最可能在哪些地方失败、变贵、变慢、变危险或产生副作用",
            "技术存在后，社会制度、职业分工和日常动作会怎样被改写",
        ],
        "source_types": [
            "论文、大学/研究机构说明、标准组织、工程资料和高质量综述",
            "产业报告、技术路线图、可靠科普和专家访谈",
            "能说明限制和失败模式的资料优先于只介绍愿景的资料",
        ],
    },
    "worldbuilding_mechanism": {
        "hints": ["架空", "魔法", "王国", "宗教", "贵族", "制度", "势力", "城镇", "习俗", "世界观", "worldbuilding", "fantasy"],
        "query_terms": ["social mechanism", "institutional design", "anthropology material culture"],
        "questions": [
            "如果没有现实一比一对应，这个设定在世界内部靠什么重复运行",
            "谁维护它、谁从中获益、谁被排除、谁承担成本",
            "它会留下什么可见物件、称呼、流程、职业或误读空间",
        ],
        "source_types": [
            "本地 Wiki、设定、人物关系和正文状态",
            "历史、人类学、社会学、制度设计和物质文化参照",
            "能帮助构造机制的类比，而不是要求照搬现实",
        ],
    },
    "profession_procedure": {
        "hints": ["职业", "医生", "律师", "警察", "教师", "编辑", "记者", "金融", "调查", "手术", "取证", "审计", "procedure", "professional"],
        "query_terms": ["professional workflow", "standard procedure", "field guide"],
        "questions": [
            "这个职业实际能做什么、不能做什么、必须留下什么记录",
            "专业流程中的等待、交接、权限、责任和失败点在哪里",
            "哪些动作能自然显出专业性，而不是让角色解释职业知识",
        ],
        "source_types": [
            "专业协会、官方指南、标准流程、培训资料和行业手册",
            "可靠案例、访谈、公开文书或专业机构说明",
            "能区分地区和时代差异的来源",
        ],
    },
    "authority": {
        "hints": ["教会", "法庭", "审判", "贵族", "许可", "印章", "图案", "牧杖", "文书", "书记", "authority", "court", "church", "seal"],
        "query_terms": ["institutional authority", "legal procedure", "seals charters clerks", "sealing wax seal impression"],
        "questions": [
            "谁有资格证明、拖延、检查、指控或排除他人",
            "什么记录、封印、见证、誓言或仪式能让权力变得可见",
            "哪些人能读懂权力标记，哪些人只会感到它不寻常",
        ],
        "source_types": [
            "关于封印、特许状、法庭、书记职务和文书的博物馆或档案馆页面",
            "关于法律、教会或贵族行政的学术/大学综述",
            "接近一手材料的目录、翻译特许状、法庭记录或家族记录",
        ],
    },
    "travel_post": {
        "hints": ["路", "马", "驿", "旅店", "渡口", "邮", "信", "桥", "邮差", "驿站", "post", "postal", "road", "inn"],
        "query_terms": ["early modern postal system", "post roads relay horses", "mail coach courier route"],
        "questions": [
            "牲口、天气、通行税、修路、护送、路线知识或疲劳如何拖慢移动",
            "陌生人和消息会在哪些地方变得可见：城门、旅店、渡口、市场或驿站",
            "信息如何通过书信、传闻、仆人、商人、信使、公告和官方包裹流动",
        ],
        "source_types": [
            "邮政制度史、道路史和路线描述",
            "覆盖邮路、信使、急件、旅店、桥梁、渡口和驿站的博物馆或档案馆材料",
            "可获得时，查旅行日记、书信、账本和地图",
        ],
    },
}

DEFAULT_LENS = {
    "query_terms": ["reference mechanism", "material culture", "social practice"],
    "questions": [
        "这个细节需要现实参照、内部世界机制、职业流程、技术约束，还是只需要叙事回收",
        "谁维护它、谁识别它、谁误读它、谁为它付出成本",
        "它能变成什么页面动作，而不是停留在解释性设定里",
    ],
    "source_types": [
        "与问题最接近的可靠来源：官方、学术、博物馆、档案、专业协会、论文或高质量综述",
        "本地 Wiki、设定、人物关系和正文状态",
        "能说明机制、限制和失败模式的材料优先",
    ],
}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8-sig")


def load_config() -> dict[str, Any]:
    if CONFIG_PATH.exists():
        return load_json(CONFIG_PATH)
    return {}


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def resolve_path(value: str | None, default: Path) -> Path:
    if not value:
        return default
    path = Path(value)
    if not path.is_absolute():
        path = ROOT / path
    return path


def default_paths(config: dict[str, Any], *, legacy: bool) -> dict[str, Path]:
    if legacy:
        return {
            "markdown": resolve_path(config.get("historical_workbench_markdown_output"), LEGACY_REPORT),
            "json": resolve_path(config.get("historical_workbench_json_output"), LEGACY_JSON),
            "template": resolve_path(config.get("historical_workbench_source_template_output"), LEGACY_TEMPLATE),
            "ledger": resolve_path(config.get("historical_workbench_source_ledger"), LEGACY_LEDGER),
        }
    return {
        "markdown": resolve_path(config.get("reference_workbench_markdown_output"), DEFAULT_REPORT),
        "json": resolve_path(config.get("reference_workbench_json_output"), DEFAULT_JSON),
        "template": resolve_path(config.get("reference_workbench_source_template_output"), DEFAULT_TEMPLATE),
        "ledger": resolve_path(config.get("reference_workbench_source_ledger"), DEFAULT_LEDGER),
    }


def extract_terms(question: str) -> list[str]:
    pieces = re.split(r"[\s,，、。！？；;：（）()《》“”\"‘’\[\]{}<>]+", question)
    terms: list[str] = []
    for piece in pieces:
        token = piece.strip()
        if len(token) >= 2 and token not in terms:
            terms.append(token)
    return terms[:18]


def choose_lenses(question: str, domain: str = "auto") -> list[tuple[str, dict[str, Any]]]:
    lowered = question.lower()
    hits: list[tuple[int, str, dict[str, Any]]] = []
    if domain and domain != "auto":
        aliases = {
            "history": "history_material_culture",
            "historical": "history_material_culture",
            "modern": "modern_reality",
            "science": "science_technology",
            "technology": "science_technology",
            "worldbuilding": "worldbuilding_mechanism",
            "profession": "profession_procedure",
        }
        key = aliases.get(domain, domain)
        if key in LENSES:
            hits.append((5, key, LENSES[key]))
    for name, lens in LENSES.items():
        score = sum(1 for hint in lens["hints"] if hint.lower() in lowered)
        if score:
            hits.append((score, name, lens))
    deduped: dict[str, tuple[int, str, dict[str, Any]]] = {}
    for score, name, lens in hits:
        if name not in deduped or score > deduped[name][0]:
            deduped[name] = (score, name, lens)
    ordered = sorted(deduped.values(), key=lambda item: (-item[0], item[1]))
    if ordered:
        return [(name, lens) for _, name, lens in ordered[:3]]
    return [("general_reference_mechanism", DEFAULT_LENS)]


def build_search_queries(question: str, lenses: list[tuple[str, dict[str, Any]]], terms: list[str]) -> list[str]:
    compact_terms = " ".join(terms[:5]) if terms else question
    queries = [
        f"{question} reference source",
        f"{compact_terms} mechanism evidence",
    ]
    for _, lens in lenses:
        for query_term in lens.get("query_terms", [])[:3]:
            queries.append(f"{compact_terms} {query_term}")
    seen: set[str] = set()
    unique: list[str] = []
    for query in queries:
        cleaned = re.sub(r"\s+", " ", query).strip()
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            unique.append(cleaned)
    return unique[:10]


def load_question_packets(path_value: str | None) -> list[dict[str, Any]]:
    if not path_value:
        return []
    path = resolve_path(path_value, ROOT / path_value)
    data = load_json(path)
    packets: list[dict[str, Any]] = []
    if isinstance(data, list):
        packets = [item for item in data if isinstance(item, dict)]
    elif isinstance(data, dict):
        if data.get("kind") == "detail_support_question":
            packets = [data]
        elif isinstance(data.get("question_packets"), list):
            packets = [item for item in data["question_packets"] if isinstance(item, dict)]
        elif isinstance(data.get("candidates"), list):
            for candidate in data["candidates"]:
                if isinstance(candidate, dict) and isinstance(candidate.get("question_packet"), dict):
                    packets.append(candidate["question_packet"])
    else:
        raise ValueError(f"Unsupported question packet format: {path}")
    return [packet for packet in packets if packet.get("kind") == "detail_support_question" or packet.get("workbench_question")]


def select_question_packet(packets: list[dict[str, Any]], detail: str | None) -> dict[str, Any] | None:
    if not packets:
        return None
    if detail:
        for packet in packets:
            if packet.get("detail") == detail or detail in str(packet.get("detail", "")):
                return packet
    preferred = [packet for packet in packets if packet.get("workbench_question")]
    return preferred[0] if preferred else packets[0]


def question_from_packet(packet: dict[str, Any] | None) -> str | None:
    if not packet:
        return None
    if packet.get("workbench_question"):
        return str(packet["workbench_question"])
    questions = packet.get("support_questions")
    if isinstance(questions, list) and questions:
        return str(questions[0])
    if packet.get("detail"):
        return f"围绕“{packet['detail']}”这个高显著细节，寻找能支撑其存在的参照、机制、材料限制或叙事责任。"
    return None


def packet_summary(packet: dict[str, Any] | None) -> dict[str, Any] | None:
    if not packet:
        return None
    return {
        "kind": packet.get("kind", "detail_support_question"),
        "detail": packet.get("detail"),
        "support_state": packet.get("support_state"),
        "salience_score": packet.get("salience_score"),
        "signals": packet.get("signals", []),
        "support_questions": packet.get("support_questions", []),
        "source_occurrences": packet.get("source_occurrences", []),
        "boundary": packet.get("handoff_boundary", "可选准备材料；不是 canon。"),
    }


def source_template(question: str, linked_packet: dict[str, Any] | None = None) -> dict[str, Any]:
    template: dict[str, Any] = {
        "schema_version": "0.5",
        "question": question,
        "sources": [
            {
                "title": "",
                "url": "",
                "publisher": "",
                "date": "",
                "source_type": "official|academic|university|museum|archive|library|primary|encyclopedia|paper|standard|professional|news|specialist|other",
                "support_role": "external_reference|project_canon|project_draft|design_premise",
                "path": "",
                "reliability": "high|medium|low",
                "notes": [
                    "用自己的话记录这个来源实际支持了什么。",
                    "尽量转述并保留 URL；如需引用，保持短引文。",
                ],
                "mechanisms": [
                    "这个来源支持的、可用于场景的机制、习惯、物件、流程、限制、失败模式或社会行为。"
                ],
                "limits": [
                    "这个来源不能证明什么，或它与当前小说设定之间的适配边界在哪里。"
                ],
            }
        ],
    }
    if linked_packet:
        template["linked_detail"] = linked_packet.get("detail")
        template["detail_support_questions"] = linked_packet.get("support_questions", [])
    return template


def normalize_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    text = str(value).strip()
    if not text:
        return []
    return [item.strip() for item in re.split(r"\n+|；|;", text) if item.strip()]


def normalize_support_role(value: Any) -> str | None:
    if value is None:
        return None
    role = str(value).strip().lower().replace("-", "_")
    aliases = {
        "external": "external_reference",
        "reference": "external_reference",
        "outside": "external_reference",
        "canon": "project_canon",
        "wiki": "project_canon",
        "knowledge": "project_canon",
        "knowledge_base": "project_canon",
        "draft": "project_draft",
        "manuscript": "project_draft",
        "current_draft": "project_draft",
        "design": "design_premise",
        "premise": "design_premise",
        "brainstorm": "design_premise",
        "temporary": "design_premise",
    }
    role = aliases.get(role, role)
    return role if role in SUPPORT_ROLES else None


def infer_support_role(raw: dict[str, Any], source_type: str) -> str:
    explicit = normalize_support_role(raw.get("support_role") or raw.get("evidence_role") or raw.get("role") or raw.get("origin"))
    if explicit:
        return explicit

    source_type = source_type.lower()
    path_text = str(raw.get("path") or raw.get("source_path") or "").replace("\\", "/")
    url_text = str(raw.get("url") or "")
    tags = {tag.lower() for tag in normalize_list(raw.get("tags"))}

    if source_type in INTERNAL_CANON_TYPES or "project_canon" in tags or "novel_assistant/knowledge_base" in path_text or "设定相关/" in path_text:
        return "project_canon"
    if source_type in PROJECT_DRAFT_TYPES or "project_draft" in tags or "第一卷/正文" in path_text or "manuscript" in path_text.lower():
        return "project_draft"
    if source_type in DESIGN_PREMISE_TYPES or "design_premise" in tags:
        return "design_premise"
    if url_text.startswith(("http://", "https://")) or source_type in PREFERRED_SOURCE_TYPES or source_type in {"news", "specialist"}:
        return "external_reference"
    return "unspecified"


def normalize_source(raw: dict[str, Any], index: int) -> dict[str, Any]:
    reliability = str(raw.get("reliability") or raw.get("confidence") or "unknown").lower()
    if reliability not in SOURCE_RELIABILITY:
        reliability = "unknown"
    source_type = str(raw.get("source_type") or raw.get("type") or "other").lower()
    support_role = infer_support_role(raw, source_type)
    return {
        "id": str(raw.get("id") or f"source_{index:02d}"),
        "title": str(raw.get("title") or raw.get("name") or f"Untitled source {index}").strip(),
        "url": str(raw.get("url") or "").strip(),
        "path": str(raw.get("path") or raw.get("source_path") or "").strip(),
        "publisher": str(raw.get("publisher") or raw.get("site") or "").strip(),
        "date": str(raw.get("date") or "").strip(),
        "source_type": source_type,
        "support_role": support_role,
        "reliability": reliability,
        "notes": normalize_list(raw.get("notes") or raw.get("claims") or raw.get("summary") or raw.get("note")),
        "mechanisms": normalize_list(raw.get("mechanisms") or raw.get("usable_mechanisms") or raw.get("mechanism")),
        "limits": normalize_list(raw.get("limits") or raw.get("caveats") or raw.get("limit")),
        "tags": normalize_list(raw.get("tags")),
        "added_at": str(raw.get("added_at") or ""),
    }


def parse_source_arg(value: str) -> dict[str, Any]:
    text = value.strip()
    if not text:
        return {}
    if text.startswith("{"):
        parsed = json.loads(text)
        if not isinstance(parsed, dict):
            raise ValueError("--source JSON must be an object")
        return parsed
    parts = [part.strip() for part in text.split("|")]
    source: dict[str, Any] = {"title": parts[0] if parts else ""}
    if len(parts) >= 2:
        source["url"] = parts[1]
    if len(parts) >= 3:
        source["notes"] = [parts[2]]
    if len(parts) >= 4:
        source["publisher"] = parts[3]
    if len(parts) >= 5:
        source["source_type"] = parts[4]
    if len(parts) >= 6:
        source["reliability"] = parts[5]
    if len(parts) >= 7:
        source["limits"] = [parts[6]]
    if len(parts) >= 8:
        source["support_role"] = parts[7]
    return source


def empty_ledger(question: str | None = None) -> dict[str, Any]:
    return {
        "schema_version": "0.1",
        "kind": "reference_source_ledger",
        "question": question or "",
        "created_at": now(),
        "updated_at": now(),
        "truth_boundary": "临时来源台账。不是 canon，不是检索正本，也不是世界规则。",
        "sources": [],
    }


def load_ledger(path: Path, question: str | None = None) -> dict[str, Any]:
    if not path.exists():
        return empty_ledger(question)
    data = load_json(path)
    if not isinstance(data, dict):
        raise ValueError(f"Unsupported source ledger format: {path}")
    data.setdefault("schema_version", "0.1")
    data.setdefault("kind", "reference_source_ledger")
    data.setdefault("question", question or "")
    data.setdefault("created_at", now())
    data.setdefault("truth_boundary", "临时来源台账。不是 canon，不是检索正本，也不是世界规则。")
    data["sources"] = [normalize_source(item, index + 1) for index, item in enumerate(data.get("sources", [])) if isinstance(item, dict)]
    return data


def save_ledger(path: Path, ledger: dict[str, Any]) -> None:
    ledger["updated_at"] = now()
    write_json(path, ledger)


def source_from_args(args: argparse.Namespace, source_id: str) -> dict[str, Any]:
    return normalize_source(
        {
            "id": args.id or source_id,
            "title": args.title,
            "url": args.url,
            "path": args.path,
            "publisher": args.publisher,
            "date": args.date,
            "source_type": args.source_type,
            "support_role": args.support_role,
            "reliability": args.reliability,
            "notes": args.note,
            "mechanisms": args.mechanism,
            "limits": args.limit,
            "tags": args.tag,
            "added_at": now(),
        },
        1,
    )


def load_sources(paths: list[str], inline_sources: list[str], ledger_path: Path | None = None) -> tuple[list[dict[str, Any]], dict[str, Any] | None]:
    raw_sources: list[dict[str, Any]] = []
    ledger_meta: dict[str, Any] | None = None

    if ledger_path and ledger_path.exists():
        ledger = load_ledger(ledger_path)
        ledger_meta = {
            "path": ledger_path.relative_to(ROOT).as_posix() if ledger_path.is_relative_to(ROOT) else str(ledger_path),
            "question": ledger.get("question", ""),
            "source_count": len(ledger.get("sources", [])),
        }
        raw_sources.extend(ledger.get("sources", []))

    for value in inline_sources:
        parsed = parse_source_arg(value)
        if parsed:
            raw_sources.append(parsed)

    for value in paths:
        path = resolve_path(value, ROOT / value)
        data = load_json(path)
        if isinstance(data, list):
            raw_sources.extend(item for item in data if isinstance(item, dict))
        elif isinstance(data, dict):
            sources = data.get("sources", [])
            if isinstance(sources, list):
                raw_sources.extend(item for item in sources if isinstance(item, dict))
            elif data.get("title") or data.get("url"):
                raw_sources.append(data)
        else:
            raise ValueError(f"Unsupported source notes format: {path}")

    normalized = [normalize_source(item, index + 1) for index, item in enumerate(raw_sources)]
    return normalized, ledger_meta


def confidence_from_sources(sources: list[dict[str, Any]]) -> dict[str, Any]:
    if not sources:
        return {
            "level": "unverified",
            "reason": "尚未提供来源笔记。把它视为研究计划，不要视为事实结论。",
        }
    external_sources = [source for source in sources if source["support_role"] == "external_reference"]
    canon_sources = [source for source in sources if source["support_role"] == "project_canon"]
    draft_sources = [source for source in sources if source["support_role"] == "project_draft"]
    design_sources = [source for source in sources if source["support_role"] == "design_premise"]

    score = sum(SOURCE_RELIABILITY.get(source["reliability"], 1) for source in external_sources)
    preferred = sum(1 for source in external_sources if source["source_type"] in PREFERRED_SOURCE_TYPES)
    if canon_sources and external_sources and score >= 3:
        return {
            "level": "grounded",
            "reason": f"{len(canon_sources)} 条项目正本来源，{len(external_sources)} 条外部参照，外部可靠性分数 {score}。",
        }
    if canon_sources and not external_sources:
        return {
            "level": "project_bound",
            "reason": f"{len(canon_sources)} 条项目正本来源；适合判断世界内部一致性，但不等同于外部史料支撑。",
        }
    if not external_sources and draft_sources:
        return {
            "level": "draft_bound",
            "reason": f"{len(draft_sources)} 条当前草稿来源；适合判断现稿连续性，但可随正文重构变化。",
        }
    if not external_sources and design_sources:
        return {
            "level": "design_only",
            "reason": f"{len(design_sources)} 条临时设计前提；只能作为候选机制，不能当作事实或 canon。",
        }
    if score >= 7 and preferred >= 2:
        level = "high"
    elif score >= 4 and preferred >= 1:
        level = "medium"
    else:
        level = "low"
    return {
        "level": level,
        "reason": f"{len(external_sources)} 条外部来源笔记，{preferred} 条属于优先来源类型，可靠性分数 {score}。",
    }


def support_profile(sources: list[dict[str, Any]]) -> dict[str, Any]:
    counts = {role: 0 for role in SUPPORT_ROLES}
    for source in sources:
        counts[source.get("support_role", "unspecified")] = counts.get(source.get("support_role", "unspecified"), 0) + 1

    if counts["external_reference"] and counts["project_canon"]:
        use_state = "外部参照与项目正本都有支撑，适合进入本轮写作判断；是否沉淀仍需作者确认。"
    elif counts["project_canon"]:
        use_state = "主要由项目正本支撑，适合判断世界内部边界。"
    elif counts["external_reference"]:
        use_state = "主要由外部参照支撑，适合提供类比、机制和质感，不自动成为世界规则。"
    elif counts["project_draft"]:
        use_state = "主要由当前草稿支撑，适合检查现稿连续性，不能提前硬化为长期设定。"
    elif counts["design_premise"]:
        use_state = "主要由临时设计前提支撑，适合继续推演，不适合当作定论。"
    else:
        use_state = "来源地位不足，使用前应先标明来源属于哪一层。"

    return {
        "counts": counts,
        "labels": SUPPORT_ROLE_LABELS,
        "boundaries": SUPPORT_ROLE_BOUNDARIES,
        "use_state": use_state,
    }


def collect_mechanisms(sources: list[dict[str, Any]]) -> list[dict[str, Any]]:
    mechanisms: list[dict[str, Any]] = []
    for source in sources:
        items = source["mechanisms"] or source["notes"]
        for item in items:
            mechanisms.append(
                {
                    "text": item,
                    "source_id": source["id"],
                    "source_title": source["title"],
                    "source_url": source["url"],
                    "source_path": source["path"],
                    "support_role": source["support_role"],
                    "support_role_label": SUPPORT_ROLE_LABELS.get(source["support_role"], source["support_role"]),
                    "confidence": source["reliability"],
                }
            )
    return mechanisms


def infer_gaps(sources: list[dict[str, Any]], ledger_meta: dict[str, Any] | None = None, question: str | None = None) -> list[str]:
    gaps: list[str] = []
    if not sources:
        return ["尚未记录来源笔记。"]
    external_sources = [source for source in sources if source["support_role"] == "external_reference"]
    if external_sources and not any(source["source_type"] in PREFERRED_SOURCE_TYPES for source in external_sources):
        gaps.append("没有优先来源类型的来源笔记。")
    if not any(source["limits"] for source in sources):
        gaps.append("没有记录来源限制；类比边界可能过软。")
    if any(source["support_role"] == "unspecified" for source in sources):
        gaps.append("有来源未标明地位；使用前应区分它是外部参照、项目正本、当前草稿还是临时设计前提。")
    if any(source["support_role"] == "design_premise" for source in sources) and not any(source["support_role"] in {"external_reference", "project_canon"} for source in sources):
        gaps.append("当前只有临时设计前提，没有外部参照或项目正本支撑；适合脑暴，不适合作为定论。")
    if len(sources) == 1:
        gaps.append("当前只有一条来源笔记；如果该细节会变得醒目，需要谨慎使用可信度。")
    if ledger_meta and question and ledger_meta.get("question") and ledger_meta["question"] not in question and question not in ledger_meta["question"]:
        gaps.append("来源台账的问题与本次综合问题不完全一致；使用时要检查来源是否仍然贴合。")
    return gaps


def visible_handles_for_source(source: dict[str, Any]) -> list[str]:
    title = source.get("title", "").lower()
    text = "\n".join(source.get("mechanisms", []) + source.get("notes", [])).lower()
    categories = [
        (
            "medicine",
            r"药|医|apothec|pharmacy|doctor|medicine|guild|采购|行会|账",
            r"apothec|pharmacy|doctor|medicine|药|医",
            ["账簿或清单", "称量和封包", "职业问答", "信用关系", "材料短缺或调货"],
        ),
        (
            "authority",
            r"审|法|inquisition|court|church|authority|seal|文书|公告|证人|召唤|教会|权力",
            r"inquisition|court|church|authority|trial|审|法|教会",
            ["文书或印记", "公告和传唤", "书记或见证人", "地方协力", "被询问者的回避"],
        ),
        (
            "books",
            r"书|chapbook|print|market|摊|读物|印刷|集市|货郎",
            r"chapbook|book|print|书|读物|印刷",
            ["临时摊位", "廉价读物", "集市流动", "读写能力差异", "传抄或朗读"],
        ),
        (
            "craft",
            r"工具|材料|craft|tool|object|器械|铁|木|火漆|封印|封蜡|封缄|铁匠|铁工|修造|马具|锅架|车轮|马掌",
            r"blacksmith|craft|tool|object|material|铁匠|工艺|工具",
            ["物件磨损", "工具使用", "材料限制", "修补痕迹", "识别者和误读者"],
        ),
        (
            "travel",
            r"邮|驿|post|mail|courier|road|bridge|道路|路况|绕路|邮路|商路|军道|坏桥|旧桥|桥梁|书信|信件|通信|邮袋|消息|旅店|驿马|马车|牲口",
            r"post|mail|courier|postal|road|bridge|邮|驿|通信",
            ["递送路径", "等待时间", "交接动作", "路况或延误", "旁人对消息的反应"],
        ),
    ]
    scored: list[tuple[int, int, list[str]]] = []
    for order, (_, text_pattern, title_pattern, handles) in enumerate(categories):
        score = len(re.findall(text_pattern, text))
        if re.search(title_pattern, title):
            score += 4
        if score:
            scored.append((score, order, handles))
    if not scored:
        return ["物件状态", "费用或成本", "记录或凭证", "权限差异", "失败点"]
    scored.sort(key=lambda item: (-item[0], item[1]))
    return scored[0][2]


def use_boundary_for_source(source: dict[str, Any]) -> str:
    role = source.get("support_role", "unspecified")
    if role == "project_canon":
        return "可作为强边界使用，但正文仍只呈现当前视角能知道或接触的部分。"
    if role == "project_draft":
        return "用于现稿连续性判断；如果正文重构，相关呈现也可以跟着调整。"
    if role == "design_premise":
        return "只作为候选设计；作者确认前不要写成稳定制度或术语。"
    if role == "external_reference":
        return "作为类比和机制支撑；不要把现实来源名称直接搬进架空正文。"
    return "来源地位不明；使用前先判断它属于正本、草稿、外部参照还是临时设计。"


def build_writing_adaptation(sources: list[dict[str, Any]], mechanisms: list[dict[str, Any]]) -> dict[str, Any]:
    by_id = {source["id"]: source for source in sources}
    entries: list[dict[str, Any]] = []
    for mechanism in mechanisms[:16]:
        source = by_id.get(mechanism["source_id"])
        if not source:
            continue
        entries.append(
            {
                "mechanism": mechanism["text"],
                "source_id": source["id"],
                "source_title": source["title"],
                "support_role": source["support_role"],
                "support_role_label": SUPPORT_ROLE_LABELS.get(source["support_role"], source["support_role"]),
                "visible_handles": visible_handles_for_source(source),
                "backstage_boundary": use_boundary_for_source(source),
                "limits": source.get("limits", [])[:2],
                "confidence": source.get("reliability", "unknown"),
            }
        )
    return {
        "page_disclosure_rule": "参照和机制先用于让 agent 推理诚实；入文时只写当前视角能观察、误解、利用、承受或被迫处理的部分。",
        "entries": entries,
        "empty_state": "没有可转化的来源机制；此时 synthesis 只能支持研究计划，不能支撑具体入文细节。",
    }


def build_prepare_report(question: str, *, domain: str, linked_packet: dict[str, Any] | None = None, legacy: bool = False, ledger_path: Path | None = None) -> dict[str, Any]:
    terms = extract_terms(question)
    lenses = choose_lenses(question, domain)
    return {
        "schema_version": "0.5",
        "workbench": "historical_workbench_compat" if legacy else "reference_workbench",
        "mode": "prepare",
        "domain": domain,
        "generated_at": now(),
        "question": question,
        "language_policy": {
            "creative_language": "zh-CN",
            "machine_fields": "en",
            "reference_lookup": "zh-CN + en",
        },
        "linked_question_packet": packet_summary(linked_packet),
        "keywords": terms,
        "lenses": [
            {
                "id": name,
                "research_questions": lens["questions"],
                "preferred_source_types": lens["source_types"],
            }
            for name, lens in lenses
        ],
        "search_queries": build_search_queries(question, lenses, terms),
        "source_template": source_template(question, linked_packet),
        "source_ledger_path": ledger_path.relative_to(ROOT).as_posix() if ledger_path and ledger_path.is_relative_to(ROOT) else str(ledger_path or ""),
        "runtime_protocol": [
            "先读取本地设定约束。",
            "当写作判断依赖外部参照时，使用 Codex 联网查证可靠来源。",
            "来源台账只记录已检查来源的笔记、机制、限制、URL 或项目路径，并标明来源地位。",
            "把关联的细节问题包视为可选准备材料，不视为必走工作流。",
            "报告只支持当前研究和写作判断，不是 canon；只有作者明确确认后才同步。",
        ],
        "truth_boundary": "临时参照支持。不是 canon，不是检索正本，也不是世界规则。",
    }


def build_synthesis_report(
    question: str,
    sources: list[dict[str, Any]],
    *,
    domain: str,
    linked_packet: dict[str, Any] | None = None,
    legacy: bool = False,
    ledger_meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    terms = extract_terms(question)
    lenses = choose_lenses(question, domain)
    confidence = confidence_from_sources(sources)
    mechanisms = collect_mechanisms(sources)
    return {
        "schema_version": "0.5",
        "workbench": "historical_workbench_compat" if legacy else "reference_workbench",
        "mode": "synthesize",
        "domain": domain,
        "generated_at": now(),
        "question": question,
        "language_policy": {
            "creative_language": "zh-CN",
            "machine_fields": "en",
            "reference_lookup": "zh-CN + en",
        },
        "linked_question_packet": packet_summary(linked_packet),
        "keywords": terms,
        "lenses": [
            {
                "id": name,
                "research_questions": lens["questions"],
                "preferred_source_types": lens["source_types"],
            }
            for name, lens in lenses
        ],
        "search_queries": build_search_queries(question, lenses, terms),
        "sources": sources,
        "source_count": len(sources),
        "source_ledger": ledger_meta,
        "support_profile": support_profile(sources),
        "confidence": confidence,
        "grounded_mechanisms": mechanisms,
        "writing_adaptation": build_writing_adaptation(sources, mechanisms),
        "fiction_use": {
            "scene_entry_points": [
                "把机制转成页面上某个人必须执行的动作。",
                "让记录、物件、见证人、费用、队列、路线、权限或延误把社会秩序显出来。",
                "把外部参照当成对虚构世界的压力测试和想象资源，而不是要求照搬现实。",
                "如果某个细节变得醒目，就让它拥有来源、用途、成本、识别方式、失效方式或后续后果。",
            ],
            "adaptation_boundary": "这份报告支持类比和机制设计。作者确认前，它不会成为设定规则。",
        },
        "gaps": infer_gaps(sources, ledger_meta, question),
        "truth_boundary": "临时参照支持。不是 canon，不是检索正本，也不是世界规则。",
    }


def render_source_line(source: dict[str, Any]) -> str:
    role_label = SUPPORT_ROLE_LABELS.get(source.get("support_role", "unspecified"), source.get("support_role", "unspecified"))
    label = f"{source['title']} [{role_label}; {source['source_type']}; {source['reliability']}]"
    if source.get("publisher"):
        label += f", {source['publisher']}"
    if source.get("date"):
        label += f", {source['date']}"
    if source.get("url"):
        label += f" - {source['url']}"
    elif source.get("path"):
        label += f" - {source['path']}"
    return label


def render_linked_packet(lines: list[str], packet: dict[str, Any] | None) -> None:
    if not packet:
        return
    lines.extend(["", "## 关联细节问题", ""])
    lines.append(f"- 细节：{packet.get('detail')}")
    if packet.get("support_state"):
        lines.append(f"- 支撑状态：{packet.get('support_state')}")
    if packet.get("signals"):
        lines.append(f"- 信号：{', '.join(packet.get('signals', []))}")
    if packet.get("support_questions"):
        lines.append("- 支撑问题：")
        for question in packet["support_questions"][:4]:
            lines.append(f"  - {question}")
    lines.append("- 边界：可选准备材料；它不要求调用另一个 skill，也不是 canon。")


def render_prepare_markdown(report: dict[str, Any]) -> str:
    title = "历史工作台" if report["workbench"] == "historical_workbench_compat" else "参照工作台"
    lines = [
        f"# {title}",
        "",
        "- 模式：prepare",
        f"- 参照域：{report['domain']}",
        f"- 问题：{report['question']}",
        f"- 生成时间：{report['generated_at']}",
        f"- 边界：{report['truth_boundary']}",
        f"- 关键词：{', '.join(report['keywords']) if report['keywords'] else 'none'}",
    ]
    if report.get("source_ledger_path"):
        lines.append(f"- 来源台账：`{report['source_ledger_path']}`")
    render_linked_packet(lines, report.get("linked_question_packet"))
    lines.extend(
        [
            "",
            "## 外部检索简报",
            "",
            "当写作判断依赖外部事实、制度、技术、职业或物质细节时，使用 Codex 联网查证。优先寻找能解释机制的来源，而不只是证明某个词存在过。",
            "",
            "检索问题：",
        ]
    )
    for query in report["search_queries"]:
        lines.append(f"- {query}")
    lines.append("")
    lines.append("## 研究视角")
    for lens in report["lenses"]:
        lines.append("")
        lines.append(f"### {lens['id']}")
        lines.append("研究问题：")
        for item in lens["research_questions"]:
            lines.append(f"- {item}")
        lines.append("")
        lines.append("优先来源类型：")
        for item in lens["preferred_source_types"]:
            lines.append(f"- {item}")
    lines.append("")
    lines.append("## 来源笔记模板")
    lines.append("")
    lines.append("只填写 agent 实际检查过的来源。作者确认机制可沉淀前，它保持临时状态。")
    lines.append("")
    lines.append("```json")
    lines.append(json.dumps(report["source_template"], ensure_ascii=False, indent=2))
    lines.append("```")
    lines.append("")
    lines.append("## 来源输入")
    lines.append("")
    lines.append("可以用 `source add` 把已检查网页、项目 Wiki、正文草稿或临时设计前提追加到来源台账，再用 `synthesize` 综合。")
    lines.append("")
    lines.append("来源地位：`external_reference` 外部参照，`project_canon` 项目正本，`project_draft` 当前草稿，`design_premise` 临时设计前提。")
    lines.append("")
    lines.append("## 运行边界")
    for item in report["runtime_protocol"]:
        lines.append(f"- {item}")
    lines.append("")
    return "\n".join(lines)


def render_synthesis_markdown(report: dict[str, Any]) -> str:
    title = "历史工作台" if report["workbench"] == "historical_workbench_compat" else "参照工作台"
    lines = [
        f"# {title}",
        "",
        "- 模式：synthesis",
        f"- 参照域：{report['domain']}",
        f"- 问题：{report['question']}",
        f"- 生成时间：{report['generated_at']}",
        f"- 边界：{report['truth_boundary']}",
        f"- 可信度：{report['confidence']['level']}（{report['confidence']['reason']}）",
    ]
    if report.get("source_ledger"):
        ledger = report["source_ledger"]
        lines.append(f"- 来源台账：`{ledger.get('path')}`（{ledger.get('source_count')} 条）")
    render_linked_packet(lines, report.get("linked_question_packet"))
    profile = report.get("support_profile", {})
    lines.extend(["", "## 来源地位"])
    lines.append(f"- 使用状态：{profile.get('use_state', '未生成来源地位判断。')}")
    for role in ("project_canon", "external_reference", "project_draft", "design_premise", "unspecified"):
        count = profile.get("counts", {}).get(role, 0)
        if count:
            label = SUPPORT_ROLE_LABELS.get(role, role)
            boundary = SUPPORT_ROLE_BOUNDARIES.get(role, "")
            lines.append(f"- {label}：{count} 条。{boundary}")
    lines.extend(["", "## 来源台账"])
    if not report["sources"]:
        lines.append("- 没有提供外部来源笔记。")
    for source in report["sources"]:
        lines.append(f"- `{source['id']}` {render_source_line(source)}")
        for note in source["notes"][:4]:
            lines.append(f"  - 笔记：{note}")
        for mechanism in source["mechanisms"][:4]:
            lines.append(f"  - 机制：{mechanism}")
        for limit in source["limits"][:3]:
            lines.append(f"  - 限制：{limit}")
    lines.append("")
    lines.append("## 有来源支撑的机制")
    if not report["grounded_mechanisms"]:
        lines.append("- 暂无有来源支撑的机制。依赖该细节前，应先联网查证并补充来源笔记。")
    for item in report["grounded_mechanisms"]:
        source_ref = item["source_id"]
        if item.get("source_url"):
            source_ref += f" <{item['source_url']}>"
        elif item.get("source_path"):
            source_ref += f" <{item['source_path']}>"
        lines.append(f"- {item['text']}（来源：{source_ref}；来源地位：{item['support_role_label']}；可信度：{item['confidence']}）")
    lines.append("")
    lines.append("## 写作转化")
    adaptation = report.get("writing_adaptation", {})
    lines.append(f"- 呈现原则：{adaptation.get('page_disclosure_rule', '先区分后台支撑与页面呈现。')}")
    entries = adaptation.get("entries", [])
    if not entries:
        lines.append(f"- {adaptation.get('empty_state', '暂无可转化机制。')}")
    for entry in entries:
        lines.append(f"- 机制：{entry['mechanism']}（来源：{entry['source_id']}；{entry['support_role_label']}；可信度：{entry['confidence']}）")
        if entry.get("visible_handles"):
            lines.append(f"  - 正文可见抓手：{'、'.join(entry['visible_handles'])}")
        lines.append(f"  - 后台边界：{entry['backstage_boundary']}")
        for limit in entry.get("limits", []):
            lines.append(f"  - 适配限制：{limit}")
    lines.append("")
    lines.append("## 写作使用")
    for item in report["fiction_use"]["scene_entry_points"]:
        lines.append(f"- {item}")
    lines.append(f"- 适配边界：{report['fiction_use']['adaptation_boundary']}")
    lines.append("")
    lines.append("## 缺口")
    if not report["gaps"]:
        lines.append("- 没有明显研究结构缺口。是否适合入文仍取决于当前场景。")
    for gap in report["gaps"]:
        lines.append(f"- {gap}")
    lines.append("")
    lines.append("## Canon 边界")
    lines.append("这份报告可以支持对话回答或临时草稿判断。只有作者确认机制、习俗、机构、物件、技术约束、来源记录或世界规则后，它才应进入 Wiki。")
    lines.append("")
    return "\n".join(lines)


def render_markdown(report: dict[str, Any]) -> str:
    if report["mode"] == "synthesize":
        return render_synthesis_markdown(report)
    return render_prepare_markdown(report)


def write_outputs(report: dict[str, Any], *, markdown_output: Path, json_output: Path, template_output: Path | None = None) -> None:
    markdown_output.parent.mkdir(parents=True, exist_ok=True)
    json_output.parent.mkdir(parents=True, exist_ok=True)
    markdown_output.write_text(render_markdown(report), encoding="utf-8-sig")
    write_json(json_output, report)
    if template_output and report["mode"] == "prepare":
        write_json(template_output, report["source_template"])


def add_common_output_args(parser: argparse.ArgumentParser, config: dict[str, Any], *, legacy: bool) -> None:
    paths = default_paths(config, legacy=legacy)
    parser.add_argument("--output", default=str(paths["markdown"].relative_to(ROOT)) if paths["markdown"].is_relative_to(ROOT) else str(paths["markdown"]), help="Markdown report path.")
    parser.add_argument("--json-output", default=str(paths["json"].relative_to(ROOT)) if paths["json"].is_relative_to(ROOT) else str(paths["json"]), help="JSON report path.")
    parser.add_argument("--ledger", default=str(paths["ledger"].relative_to(ROOT)) if paths["ledger"].is_relative_to(ROOT) else str(paths["ledger"]), help="Temporary source ledger path.")
    parser.add_argument("--domain", default="history" if legacy else "auto", help="Reference domain: auto, history, modern, science, worldbuilding, profession, authority, travel_post.")
    parser.add_argument("--question-packet", default=None, help="Optional detail_support_question JSON, packet list, or detail report JSON.")
    parser.add_argument("--detail", default=None, help="When a packet file contains multiple details, select the matching detail.")
    parser.add_argument("--print-json", "--json", action="store_true", help="Print JSON to stdout instead of writing files.")


def build_parser(config: dict[str, Any], *, legacy: bool) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Prepare, collect, or synthesize a temporary writing reference workbench.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    prepare = subparsers.add_parser("prepare", help="Prepare lookup queries, research lenses, and a source-notes template.")
    prepare.add_argument("question", nargs="?", help="Natural-language writing or reference problem.")
    paths = default_paths(config, legacy=legacy)
    prepare.add_argument("--template-output", default=str(paths["template"].relative_to(ROOT)) if paths["template"].is_relative_to(ROOT) else str(paths["template"]), help="Source-notes template path.")
    add_common_output_args(prepare, config, legacy=legacy)

    synthesize = subparsers.add_parser("synthesize", help="Synthesize inspected source notes into a temporary reference report.")
    synthesize.add_argument("question", nargs="?", help="Natural-language writing or reference problem.")
    synthesize.add_argument("--sources-json", action="append", default=[], help="JSON file with a `sources` list, or a list of source objects.")
    synthesize.add_argument("--source", action="append", default=[], help="Inline source note. Use JSON object, or title|url|note|publisher|type|reliability|limit|support_role.")
    synthesize.add_argument("--no-ledger", action="store_true", help="Do not include the default/current source ledger.")
    add_common_output_args(synthesize, config, legacy=legacy)

    source = subparsers.add_parser("source", help="Manage the temporary source ledger.")
    source_sub = source.add_subparsers(dest="source_command", required=True)

    add = source_sub.add_parser("add", help="Append an inspected source to the temporary ledger.")
    add.add_argument("--ledger", default=str(paths["ledger"].relative_to(ROOT)) if paths["ledger"].is_relative_to(ROOT) else str(paths["ledger"]))
    add.add_argument("--question", default=None, help="Optional ledger question.")
    add.add_argument("--id", default=None)
    add.add_argument("--title", required=True)
    add.add_argument("--url", default="")
    add.add_argument("--path", default="", help="Project path for internal Wiki, knowledge-base, or manuscript sources.")
    add.add_argument("--publisher", default="")
    add.add_argument("--date", default="")
    add.add_argument("--source-type", default="other")
    add.add_argument("--support-role", default=None, choices=sorted(SUPPORT_ROLES), help="Source standing: external_reference, project_canon, project_draft, design_premise, or unspecified.")
    add.add_argument("--reliability", default="medium", choices=["high", "medium", "low", "unknown"])
    add.add_argument("--note", action="append", default=[])
    add.add_argument("--mechanism", action="append", default=[])
    add.add_argument("--limit", action="append", default=[])
    add.add_argument("--tag", action="append", default=[])
    add.add_argument("--print-json", action="store_true")

    list_cmd = source_sub.add_parser("list", help="List the temporary source ledger.")
    list_cmd.add_argument("--ledger", default=str(paths["ledger"].relative_to(ROOT)) if paths["ledger"].is_relative_to(ROOT) else str(paths["ledger"]))
    list_cmd.add_argument("--print-json", action="store_true")

    clear = source_sub.add_parser("clear", help="Clear the temporary source ledger.")
    clear.add_argument("--ledger", default=str(paths["ledger"].relative_to(ROOT)) if paths["ledger"].is_relative_to(ROOT) else str(paths["ledger"]))
    clear.add_argument("--yes", action="store_true", help="Required to clear.")

    return parser


def normalize_argv(argv: list[str]) -> list[str]:
    if not argv:
        return argv
    if argv[0] in {"prepare", "synthesize", "source"}:
        return argv
    return ["prepare", *argv]


def resolve_question(args: argparse.Namespace) -> tuple[str, dict[str, Any] | None]:
    packets = load_question_packets(getattr(args, "question_packet", None))
    packet = select_question_packet(packets, getattr(args, "detail", None))
    question = getattr(args, "question", None) or question_from_packet(packet)
    if not question:
        raise SystemExit("A question is required unless --question-packet provides one.")
    return question, packet


def handle_source_command(args: argparse.Namespace) -> None:
    ledger_path = resolve_path(args.ledger, DEFAULT_LEDGER)
    if args.source_command == "clear":
        if not args.yes:
            raise SystemExit("Refusing to clear without --yes.")
        save_ledger(ledger_path, empty_ledger())
        print(f"source ledger cleared -> {ledger_path}")
        return

    ledger = load_ledger(ledger_path, getattr(args, "question", None))
    if args.source_command == "add":
        if args.question:
            ledger["question"] = args.question
        source_id = f"source_{len(ledger['sources']) + 1:02d}"
        source = source_from_args(args, source_id)
        ledger["sources"].append(source)
        save_ledger(ledger_path, ledger)
        if args.print_json:
            print(json.dumps(source, ensure_ascii=False, indent=2))
        else:
            print(f"source added -> {ledger_path} ({len(ledger['sources'])} sources)")
        return

    if args.source_command == "list":
        if args.print_json:
            print(json.dumps(ledger, ensure_ascii=False, indent=2))
            return
        print(f"source ledger -> {ledger_path}")
        print(f"question: {ledger.get('question') or '(none)'}")
        if not ledger["sources"]:
            print("no sources")
            return
        for source in ledger["sources"]:
            print(f"- {source['id']}: {render_source_line(source)}")
            if source["notes"]:
                print(f"  note: {source['notes'][0]}")
            if source["mechanisms"]:
                print(f"  mechanism: {source['mechanisms'][0]}")


def main(argv: list[str] | None = None, *, default_domain: str = "auto", legacy: bool = False) -> None:
    config = load_config()
    parser = build_parser(config, legacy=legacy)
    args = parser.parse_args(normalize_argv(list(sys.argv[1:] if argv is None else argv)))

    if args.command == "source":
        handle_source_command(args)
        return

    domain = args.domain or default_domain
    if legacy and domain == "auto":
        domain = default_domain

    markdown_output = resolve_path(args.output, default_paths(config, legacy=legacy)["markdown"])
    json_output = resolve_path(args.json_output, default_paths(config, legacy=legacy)["json"])
    ledger_path = resolve_path(args.ledger, default_paths(config, legacy=legacy)["ledger"])
    question, packet = resolve_question(args)

    if args.command == "prepare":
        report = build_prepare_report(question, domain=domain, linked_packet=packet, legacy=legacy, ledger_path=ledger_path)
        template_output = resolve_path(args.template_output, default_paths(config, legacy=legacy)["template"])
    else:
        use_ledger = not args.no_ledger
        sources, ledger_meta = load_sources(args.sources_json, args.source, ledger_path if use_ledger else None)
        report = build_synthesis_report(question, sources, domain=domain, linked_packet=packet, legacy=legacy, ledger_meta=ledger_meta)
        template_output = None

    if args.print_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return

    write_outputs(report, markdown_output=markdown_output, json_output=json_output, template_output=template_output)
    label = "historical workbench" if legacy else "reference workbench"
    print(f"{label} -> {markdown_output}")
    print(f"{label} json -> {json_output}")
    if template_output:
        print(f"source notes template -> {template_output}")


if __name__ == "__main__":
    main()
