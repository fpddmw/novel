from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI_ROOT = ROOT / "wiki"
CACHE_DIR = ROOT / ".cache"
SQLITE_INDEX_PATH = CACHE_DIR / "novel_index.sqlite"

ACTIVE_DOC_GLOBS: tuple[str, ...] = (
    "README.md",
    "AGENTS.md",
    "新版大纲.md",
    "全书素材_第二至六卷.md",
    "第一卷/**/*.md",
    "第二卷/**/*.md",
    "wiki/**/*.md",
    "设定集/README.md",
    "设定集/地图/**/*.md",
    ".agents/skills/**/*.md",
)

SEARCHABLE_EXTRA_GLOBS: tuple[str, ...] = (
    "新版大纲.md",
    "全书素材_第二至六卷.md",
    "第一卷/README.md",
    "第一卷/大纲.md",
    "第一卷/全卷时间线.md",
    "第一卷/政治设计承接.md",
    "第一卷/编年史设计/*.md",
    "第一卷/参考/*.md",
    "第一卷/正文/*.md",
    "第二卷/*.md",
)

EXCLUDED_TOP_DIRS: frozenset[str] = frozenset({
    ".git",
    ".cache",
    "归档",
    "设定集",
    "tools",
})

VALID_STATUSES: frozenset[str] = frozenset({
    "stable",
    "current_draft",
    "outline_draft",
    "planned",
    "reference",
    "pending_confirmation",
    "temporary",
    "observing",
    "deprecated",
})

PROJECTION_STATUSES: frozenset[str] = frozenset({
    "stable",
    "current_draft",
    "planned",
    "outline_draft",
    "reference",
})

PROJECTION_EXCLUDED_STATUSES: frozenset[str] = frozenset({
    "deprecated",
    "pending_confirmation",
    "temporary",
    "observing",
})

NON_EXPORT_KINDS: frozenset[str] = frozenset({
    "agent_memory",
    "author_preference",
    "guide",
})

PROJECTION_GROUPS: dict[str, tuple[str, frozenset[str], str]] = {
    "character_index": (
        "Wiki 人物",
        frozenset({"character", "character_group", "person"}),
        "设定集/01_人物.md",
    ),
    "world_reference": (
        "Wiki 世界规则与物件",
        frozenset({"mechanism", "world_reference", "practice", "term", "object", "artifact", "secret_object"}),
        "设定集/02_世界规则与物件.md",
    ),
    "volume_01_reference": (
        "Wiki 势力、地点与制度",
        frozenset({"faction", "location", "institution", "social_role"}),
        "设定集/03_势力地点与制度.md",
    ),
    "open_threads": (
        "Wiki 剧情线与事件",
        frozenset({"plot_thread", "thread", "event", "plot_device"}),
        "设定集/04_剧情线与事件.md",
    ),
}

ALL_VALID_KINDS: frozenset[str] = frozenset().union(
    NON_EXPORT_KINDS,
    *(kinds for _, kinds, _ in PROJECTION_GROUPS.values()),
)

STATUS_PRIORITY: dict[str, int] = {
    "stable": 1,
    "current_draft": 2,
    "outline_draft": 3,
    "planned": 4,
    "reference": 5,
    "pending_confirmation": 6,
    "observing": 7,
    "temporary": 8,
    "deprecated": 9,
}

VOLUME_MANUSCRIPT_DIRS: dict[int, str] = {
    1: "第一卷/正文",
    2: "第二卷/正文",
}
