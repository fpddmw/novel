---
id: wiki_readme
title: Wiki 知识库说明
kind: guide
status: reference
scope: project
aliases: [Wiki, 知识库Wiki, Markdown正本]
links: [meta_author_preferences, meta_agent_memory_policy]
source_refs: [novel_assistant/knowledge_base/README.md]
updated: 2026-06-01
---
# Wiki 知识库说明

Wiki 是长期知识的作者可读正本层。它承载 JSON 字段难以表达的复杂设定、人物关系、世界质感、创作偏好和方法论记忆。

JSON 卡片暂时仍然有效；它们是迁移来源和兼容层。后续信息量大的内容优先写成 Wiki 页面，图谱、搜索索引和向量缓存从 Wiki 与旧知识卡重建。

## 使用边界

Wiki 页面可以被检索和引用，但页面状态仍然重要。`stable` 是强边界，`current_draft` 是当前稿连续性，`planned` 是规划材料，`reference` 是参考机制，`observing` 是方法论观察。

`meta/` 下的页面不是世界正典，不创造剧情事实。它们只帮助 agent 理解作者长期偏好和协作方式。
