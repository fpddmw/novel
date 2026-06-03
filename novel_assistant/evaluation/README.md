# Evaluation Boundary

This directory is a non-runtime regression area for the local writing assistant.

It is deliberately outside `knowledge_base/`, excluded from retrieval config, and not referenced by runtime skills. Materials here can name abstract capability goals or isolated test prompts, but they are not project canon, not writing context, and not source truth.

Use it only when checking whether the assistant infrastructure has regressed. Do not copy evaluation cases into skills or knowledge cards.

Recommended check:

```powershell
python .\novel_assistant\tools\novel_assistant\validate_isolation.py
```

