# historical_workbench

## Purpose

Compatibility skill for history and material-culture reference work.

The broader capability is now `reference_workbench`. Use `historical_workbench` when the current problem is specifically historical, material-cultural, institutional, logistical, or early-modern/medieval/fantasy analogue research. For modern, science-fiction, professional, or pure worldbuilding reference questions, prefer `reference_workbench`.

## Judgement Habit

Historical support should behave like reference-to-writing evidence, not as an offline plausibility generator. The useful question is usually not "did this exact thing exist," but what mechanism would let the scene exist: who maintains it, who pays for it, who recognizes it, who is excluded by it, what object carries it, what can fail, and how people would notice it in ordinary life.

Use history and material culture as pressure and fuel. A source can deepen the invented world by offering practices, objects, bottlenecks, social roles, and failure modes. It should not flatten the fantasy setting into literal imitation, and it should not become a hard rule unless the author confirms it.

## Tool Use

`historical_workbench.py` remains available and delegates to the generic reference workbench with a historical default domain:

```powershell
python .\novel_assistant\tools\novel_assistant\historical_workbench.py prepare "当前历史或物质文化问题"
python .\novel_assistant\tools\novel_assistant\historical_workbench.py source add --title "来源标题" --url "https://..." --note "来源支持什么" --mechanism "可入文机制" --limit "适配边界"
python .\novel_assistant\tools\novel_assistant\historical_workbench.py source list
python .\novel_assistant\tools\novel_assistant\historical_workbench.py synthesize "当前历史或物质文化问题"
```

It can also read an optional detail support packet:

```powershell
python .\novel_assistant\tools\novel_assistant\historical_workbench.py prepare --question-packet "novel_assistant/reports/detail_accountability/detail_support_questions.json"
```

The script does not browse by itself. The active agent uses Codex web lookup to inspect reliable sources; the tool preserves the source ledger, synthesis report, and persistence boundary.

## Persistence

Reports and ledgers under `novel_assistant/reports/historical_workbench/` are temporary. They do not enter retrieval truth. Source notes and synthesis reports support the current decision; they become Wiki material only after explicit author confirmation.
