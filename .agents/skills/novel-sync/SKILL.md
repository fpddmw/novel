---
name: novel-sync
description: >-
  Use when the author explicitly authorizes syncing confirmed canon changes, updating
  preferences, merging or renaming Wiki entries, or checking workspace consistency in
  《西幻史诗》. Enforces single-source-of-truth updates and full CLI validation.
---

# 设定同步与一致性维护 (`novel-sync`)

本 Skill 仅在作者明确要求写入、同步、合并或修订长期正本时执行；普通讨论与探索性认可不触发入库。

## 同步前必读

1. 读取 [记忆与同步规则](../../../wiki/meta/agent_memory_policy.md)，确认授权边界、状态分层与单一来源归属。

## 标准同步闭环

1. **查影响面**（替代盲目全文猜测）：
   ```bash
   python3 tools/novel.py refs <wiki_id_or_keyword>
   ```
   若需给 Wiki ID 改名，先预览再执行：
   ```bash
   python3 tools/novel.py refs rename-id <old_id> <new_id> --dry-run
   ```
2. **只改最小正确正本**：
   - 长期设定与人物分卷行动 → 改对应 `wiki/` 页面；
   - 卷级经过、日序与当前卷状态 → 改 `新版大纲.md` / `第一卷/` / `第二卷/` 对应文件；
   - 严禁手工修改 `设定集/01~04.md`；不向 frontmatter 追加流水账式 `source_refs`（改动说明留在 Git commit 即可）。
3. **刷新日期与双向链接**：
   ```bash
   python3 tools/novel.py refs touch wiki/path/to/changed_a.md wiki/path/to/changed_b.md
   ```
4. **重建派生视图并全量验收**：
   ```bash
   python3 tools/novel.py export
   python3 tools/novel.py check --export
   ```
   必须确认返回 `Check status: PASS`（0 断链、0 孤页、0 别名冲突、0 坏相对链、0 过期导出）。

## 交付说明

同步完成后简洁回报：修改了哪几层文件、重建了哪些派生分册，以及哪些关联事项仍保持未定；不重复索取已给过的同类同步许可。
