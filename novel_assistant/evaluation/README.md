# Evaluation Boundary

This directory contains non-runtime regression material for the local writing assistant.

It is deliberately outside `knowledge_base/`, excluded from retrieval config, and not referenced as project truth.

Use it to check whether the assistant has regressed into:

- long outline generation from small prompts;
- roleplay that becomes dialogue-only;
- mechanism-first writing that suppresses character action;
- heavy review that patches weak text instead of rejecting it;
- old skill/workflow compliance.

Recommended check:

```powershell
python .\novel_assistant\tools\novel_assistant\validate_isolation.py
```

