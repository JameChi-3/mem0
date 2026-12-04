# Mem0 文档中文阅读索引

这份索引按“遇到什么问题 → 阅读哪些文档 → 能获得什么”组织 `docs/`，适合初次了解 Mem0、接入开发、自托管部署和查找具体功能。链接均指向仓库内的原始文件。

基于当前仓库统计：共有 **267 个 MDX 文件**，其中 **251 个内容页面、12 个写作模板、4 个复用片段**。下方分类目录覆盖全部 MDX 文件；图片、视频、样式等资源不计入页面数。

范围标记：**Platform** 表示托管平台，**OSS** 表示自托管开源 SDK，**Both** 表示两者均涉及。标记参考 [llms.txt](llms.txt) 和页面正文；Both 不代表两个产品或两种语言的参数完全一致，教程也可能只展示其中一种实现。

## 目录

- [先理解文档在讲什么](#先理解文档在讲什么)
- [按问题查找文档](#按问题查找文档)
- [推荐阅读路线](#推荐阅读路线)
- [分类目录与内容摘要](#分类目录与内容摘要)
- [阅读时需要留意的差异](#阅读时需要留意的差异)
- [文档维护入口](#文档维护入口)

## 先理解文档在讲什么

Mem0 为 AI 应用提供跨会话的长期记忆。应用在交互后调用 `add`，提取值得保留的事实；在下一次模型调用前使用 `search` 检索相关记忆，再由应用将结果放进提示词。默认保存的是提取后的事实，而非完整聊天记录；需要直接保存已有内容时，阅读直接导入与 `infer=False` 的说明。

文档围绕以下六件事展开：

| 主题 | 核心内容 | 阅读后的目标 |
| --- | --- | --- |
| 记忆原理 | 事实提取、去重、向量化、实体识别、检索排序 | 理解写入和检索分别做什么 |
| 产品选择 | Platform 托管服务与 OSS 自托管 SDK | 决定由谁管理模型、存储和部署 |
| 日常操作 | 新增、搜索、列举、更新、删除、历史记录 | 跑通应用中的记忆循环 |
| 记忆质量 | 范围隔离、过滤、自定义指令、重排、时间相关能力 | 减少串用户、无关事实和错误召回 |
| 工程接入 | SDK、REST、CLI、MCP、框架与插件 | 把记忆接到现有系统 |
| 长期运维 | 导入导出、过期、Dream、事件、迁移、评估 | 管理持续积累的记忆并验证效果 |

首先区分两条主线：

| 对比项 | Platform | OSS |
| --- | --- | --- |
| Python 入口 | `MemoryClient` / `AsyncMemoryClient` | `Memory` / `AsyncMemory` |
| TypeScript 入口 | `mem0ai` 的托管客户端 | `mem0ai/oss` 的 `Memory` |
| 基础设施 | 平台管理记忆服务 | 自行配置 LLM、嵌入模型、存储等组件 |
| 主要目录 | `platform/`、`api-reference/` | `open-source/`、`components/` |
| 服务端部署 | 使用托管 API | 可在进程内运行 SDK，也可部署 REST 服务与仪表盘 |
| 进阶能力 | 内置图记忆、时间推理、衰减、Dream 等 | 按组件和存储后端支持情况配置检索与重排 |

详细边界见 [Platform 与 OSS 对比](platform/platform-vs-oss.mdx)；自托管服务与仪表盘见 [Self-Hosted Setup](open-source/setup.mdx)。

## 按问题查找文档

| 我想解决的问题 | 优先阅读 | 接着阅读 / 预期收获 |
| --- | --- | --- |
| Mem0 是什么，适合放在应用的哪个位置？ | [产品介绍](introduction.mdx) | [工作原理](core-concepts/how-it-works.mdx)：理解交互后写入、回答前检索 |
| 应该选托管平台还是自己部署？ | [产品对比](platform/platform-vs-oss.mdx) | [Platform 概览](platform/overview.mdx) / [OSS 概览](open-source/overview.mdx) |
| 如何最快存入并找回第一条记忆？ | [Platform 快速开始](platform/quickstart.mdx) | OSS 使用 [Python](open-source/python-quickstart.mdx) 或 [Node](open-source/node-quickstart.mdx) 快速开始 |
| 如何让 AI 编程工具帮我接入 Mem0？ | [Vibecoding](vibecoding.mdx) | 按使用的宿主选择 [编程工具与 Agent 插件](#编程工具与-agent-插件) |
| 如何通过终端操作？ | [CLI](platform/cli.mdx) | [Agent 注册](platform/agent-signup.mdx)：了解机器注册与后续认领流程 |
| 如何让支持 MCP 的客户端使用记忆？ | [Mem0 MCP](platform/mem0-mcp.mdx) | [Claude.ai](integrations/claude-ai.mdx) 或对应宿主插件文档 |
| 如何部署自己的 API 服务和管理界面？ | [自托管部署](open-source/setup.mdx) | [OSS REST API](open-source/features/rest-api.mdx)：鉴权、API Key、请求日志和端点 |
| 如何换 LLM、嵌入模型或向量数据库？ | [OSS 配置](open-source/configuration.mdx) | [组件配置目录](#组件配置-components70-页)：按组件和供应商查阅 |
| 写入后究竟保存了什么？ | [新增记忆](core-concepts/memory-operations/add.mdx) | [工作原理](core-concepts/how-it-works.mdx)、[直接导入](platform/features/direct-import.mdx) |
| 不同用户、Agent、会话如何隔离？ | [实体范围](platform/features/entity-scoped-memory.mdx) | [隔离实战](cookbooks/essentials/entity-partitioning-playbook.mdx)；注意 OSS 的标识范围不同 |
| 如何控制只记住重要事实？ | [Platform 自定义指令](platform/features/custom-instructions.mdx) | OSS 阅读 [自定义指令](open-source/features/custom-instructions.mdx) |
| 如何按业务标签和元数据查找？ | [Platform 过滤](platform/features/v2-memory-filters.mdx) | [自定义分类](platform/features/custom-categories.mdx) / [OSS 元数据过滤](open-source/features/metadata-filtering.mdx) |
| 搜索不准，如何提高相关性？ | [搜索操作](core-concepts/memory-operations/search.mdx) | [Platform 高级检索](platform/features/advanced-retrieval.mdx) / [OSS 重排检索](open-source/features/reranker-search.mdx) |
| 如何解释 OSS 某条记忆为什么排在前面？ | [搜索操作中的 `explain`](core-concepts/memory-operations/search.mdx) | 了解 `score_details` 中的语义、关键词、实体与阈值信息 |
| 如何关联同一人物、项目和地点的事实？ | [Platform 图记忆](platform/features/graph-memory.mdx) | [工作原理](core-concepts/how-it-works.mdx)；区分实体匹配与图关系能力 |
| “上周”“目前”等时间问题如何检索？ | [时间推理](platform/features/temporal-reasoning.mdx) | [时间戳](platform/features/timestamp.mdx)：导入原始时间与查询参考时间 |
| 旧事实如何降低权重或停止出现？ | [衰减](platform/features/memory-decay.mdx)、[过期](platform/features/memory-expiration.mdx) | [Dream](platform/features/dream.mdx)、[删除](core-concepts/memory-operations/delete.mdx)：区分排序、隐藏、生命周期与删除 |
| 如何获得用户的结构化画像？ | [Profiles](platform/features/user-profiles.mdx) | [Profiles API](#profiles5-页)：Schema、异步状态、生成任务；正文标注 Beta |
| 如何处理大量并发请求？ | [Platform 异步客户端](platform/features/async-client.mdx) | OSS 使用 [AsyncMemory](open-source/features/async-memory.mdx)；后台写入完成状态另查事件 |
| 写入已返回但还搜不到，如何跟踪？ | [新增记忆 API](api-reference/memory/add-memories.mdx) | [事件详情](api-reference/events/get-event.mdx)、[Webhooks](platform/features/webhooks.mdx) |
| 如何处理图片、文本文件和 PDF？ | [Platform 多模态](platform/features/multimodal-support.mdx) | [OSS 多模态](open-source/features/multimodal-support.mdx)：按产品核对输入形式与模型要求 |
| 多人群聊如何把事实归给正确的人？ | [Group Chat](platform/features/group-chat.mdx) | [团队任务案例](cookbooks/operations/team-task-agent.mdx)：消息身份与会话范围 |
| 如何导入已有数据或导出结构化结果？ | [直接导入](platform/features/direct-import.mdx)、[记忆导出](platform/features/memory-export.mdx) | [导出教程](cookbooks/essentials/exporting-memories.mdx)、[OSS 转平台](migration/oss-to-platform.mdx) |
| 如何管理团队、租户与成员权限？ | [组织与项目](api-reference/organizations-projects.mdx) | [组织和项目 API](#组织与项目18-页)：资源隔离与成员角色 |
| 如何在仪表盘检查记忆和提取配置？ | [Mem0 Copilot](platform/copilot.mdx) | 区分托管 Copilot 与 [自托管仪表盘](open-source/setup.mdx) |
| 如何使用自己的 LLM Key？ | [Platform BYOK](platform/features/byok.mdx) | OSS 则使用 [组件配置](open-source/configuration.mdx) |
| 如何接入已有 Agent 框架或自动化工具？ | [集成总览](integrations.mdx) | [按框架分类的集成目录](#框架工具与插件-integrations37-页) |
| 有没有完整应用可参考？ | [Cookbooks 总览](cookbooks/overview.mdx) | [实战目录](#实战教程-cookbooks29-页)：按助手、业务流程与技术栈选择 |
| 升级后参数报错、返回格式变了怎么办？ | [Platform 迁移](migration/platform-v2-to-v3.mdx) / [OSS 迁移](migration/oss-v2-to-v3.mdx) | 核对实体参数位置、命名、默认值、异步处理和图能力变化 |
| 如何评价效果和查看版本变化？ | [记忆评估](core-concepts/memory-evaluation.mdx) | [变更记录](#迁移版本与贡献)：同时关注准确率、Token 开销、延迟和评测条件 |

## 推荐阅读路线

每条路线先完成一个“写入 → 检索”的最小闭环，再按需求深入；组件供应商文档适合用时查阅。

| 阅读目的 | 推荐顺序 | 阶段成果 |
| --- | --- | --- |
| 初次了解 | [介绍](introduction.mdx) → [原理](core-concepts/how-it-works.mdx) → [产品对比](platform/platform-vs-oss.mdx) | 能说明 Mem0 的职责并选定产品路线 |
| 接入托管平台 | [快速开始](platform/quickstart.mdx) → [新增](core-concepts/memory-operations/add.mdx) → [搜索](core-concepts/memory-operations/search.mdx) → [范围](platform/features/entity-scoped-memory.mdx) → [过滤](platform/features/v2-memory-filters.mdx) → 对应集成或教程 | 建立按用户隔离的记忆读写流程 |
| 使用 OSS SDK | [Python](open-source/python-quickstart.mdx) / [Node](open-source/node-quickstart.mdx) → [配置](open-source/configuration.mdx) → 对应组件 → [过滤](open-source/features/metadata-filtering.mdx) → [重排](open-source/features/reranker-search.mdx) | 使用自己选择的模型和存储运行记忆循环 |
| 部署自托管服务 | [部署](open-source/setup.mdx) → [REST API](open-source/features/rest-api.mdx) → [配置](open-source/configuration.mdx) → 按需读 [pgvector 升级](migration/server-pgvector-upgrade.mdx) | 启动服务、完成鉴权并验证请求与记忆 |
| 提升记忆质量 | [原理](core-concepts/how-it-works.mdx) → 对应产品的自定义指令 → 过滤 → 重排 → Platform 的时间推理 / Dream → [评估](core-concepts/memory-evaluation.mdx) | 从输入、召回与生命周期三个环节定位问题 |
| 维护已有系统 | 对应 [迁移指南](#迁移版本与贡献) → [SDK 变更](changelog/sdk.mdx) / [平台变更](changelog/platform.mdx) → 对应 API → 用已有数据验证 | 明确升级影响并安排回滚与验证 |

## 分类目录与内容摘要

### 全局入口与核心概念（8 页）

**摘要：** 建立长期记忆的基本模型，理解自动提取与显式修改的区别，再掌握增、搜、改、删。评估页用于了解方法、预算和适用条件。

| 文档 | 范围 | 内容要点 |
| --- | --- | --- |
| [Introduction](introduction.mdx) | Both | 产品定位、能力入口与接入方向 |
| [Vibecoding](vibecoding.mdx) | Both | 用 AI 编程工具、技能与起步提示构建记忆应用 |
| [How Mem0 Works](core-concepts/how-it-works.mdx) | Both | 消息到事实的提取流程，以及语义、关键词、实体等检索信号 |
| [Add](core-concepts/memory-operations/add.mdx) | Both | 写入消息、提取事实、附带范围与元数据 |
| [Search](core-concepts/memory-operations/search.mdx) | Both | 带范围检索、过滤、阈值、重排与 OSS 分数解释 |
| [Update](core-concepts/memory-operations/update.mdx) | Both | 显式修改已有记忆的内容和元数据 |
| [Delete](core-concepts/memory-operations/delete.mdx) | Both | 单条、批量与范围删除的使用方式 |
| [Memory Evaluation](core-concepts/memory-evaluation.mdx) | Both | LoCoMo、LongMemEval、BEAM 的评估方法与结果；注意其中图与时间能力的产品范围 |

### 托管平台 Platform（30 页）

**摘要：** 由平台承担记忆基础设施，应用主要配置身份范围、提取规则和检索行为。进阶部分覆盖图记忆、时间、生命周期、数据流转和事件通知；贡献入口另列在文末。

#### 入门与操作入口

| 文档 | 内容要点 |
| --- | --- |
| [Overview](platform/overview.mdx) | 托管服务定位、流程与功能导航 |
| [Quickstart](platform/quickstart.mdx) | 创建访问凭证并完成第一次写入和查询 |
| [Platform vs OSS](platform/platform-vs-oss.mdx) | 两种产品的共同能力、差异与选择依据，范围为 Both |
| [Agent Signup](platform/agent-signup.mdx) | Agent 创建试用账户和 Key，以及后续由人认领 |
| [CLI](platform/cli.mdx) | 终端中的初始化、记忆管理和机器可读输出 |
| [Mem0 MCP](platform/mem0-mcp.mdx) | 托管 MCP 的连接、认证、工具与排查 |
| [Copilot](platform/copilot.mdx) | 在仪表盘检查记忆、审阅配置建议并测试提取 |
| [Advanced Memory Operations](platform/advanced-memory-operations.mdx) | 复杂增搜改删、过滤、元数据与批量流程 |
| [FAQs](platform/faqs.mdx) | 关于架构、能力和记忆管理的常见问题 |
| [Pricing FAQ](platform/pricing.mdx) | 套餐、额度、计费和自带 Key 的文档说明 |

#### 范围、输入与提取

| 文档 | 内容要点 |
| --- | --- |
| [Entity-Scoped Memory](platform/features/entity-scoped-memory.mdx) | 用 `user_id`、`agent_id`、`app_id`、`run_id` 定义记忆归属 |
| [Memory Filters](platform/features/v2-memory-filters.mdx) | 字段白名单、逻辑组合、比较查询与限制；文件名保留 v2 |
| [Custom Instructions](platform/features/custom-instructions.mdx) | 项目、Agent 与单次请求层面的事实提取规则 |
| [Custom Categories](platform/features/custom-categories.mdx) | 项目默认分类、单次写入覆盖与分类优先级 |
| [Multimodal Support](platform/features/multimodal-support.mdx) | 图片、文本与 PDF 的 URL / Base64 输入示例 |
| [Group Chat](platform/features/group-chat.mdx) | 多参与者消息归属与共享会话检索；`name` 字段不决定范围 |
| [BYOK](platform/features/byok.mdx) | 配置自己的 LLM 提供商 Key、选模型和排查认证 / 限流 |

#### 检索、时间与生命周期

| 文档 | 内容要点 |
| --- | --- |
| [Advanced Retrieval](platform/features/advanced-retrieval.mdx) | 重排与检索参数的精度、延迟取舍 |
| [Graph Memory](platform/features/graph-memory.mdx) | 平台内置实体图如何关联事实并参与排序 |
| [Temporal Reasoning](platform/features/temporal-reasoning.mdx) | 事件日期与查询时间意图匹配，含 `reference_date` |
| [Memory Decay](platform/features/memory-decay.mdx) | 对常用记忆加权、对陈旧记忆降权；只影响排序 |
| [Memory Expiration](platform/features/memory-expiration.mdx) | 到期后默认不出现在搜索和列表；不删除，范围为 Both |
| [Dream](platform/features/dream.mdx) | Synthesis 综合模式、Supersede 标记过时事实、Merge 合并重复项及读取开关 |
| [Profiles](platform/features/user-profiles.mdx) | 用 JSON Schema 定义用户画像，处理生成状态与增量更新；Beta，按组织申请 |

#### 数据与运行流程

| 文档 | 内容要点 |
| --- | --- |
| [Async Client](platform/features/async-client.mdx) | Python 异步客户端与非阻塞调用 |
| [Direct Import](platform/features/direct-import.mdx) | 绕过事实推断，直接存入已整理的记忆 |
| [Memory Export](platform/features/memory-export.mdx) | 按 Pydantic Schema 与过滤条件发起结构化导出任务 |
| [Timestamps](platform/features/timestamp.mdx) | 为导入对话保留原始时间，辅助时间相关检索 |
| [Webhooks](platform/features/webhooks.mdx) | 配置回调、订阅事件并接收记忆操作通知 |
| [Feedback](platform/features/feedback-mechanism.mdx) | 对记忆提交质量反馈、原因与批量反馈流程 |

### 自托管 Open Source（13 页）

**摘要：** 分清“把 SDK 嵌入应用”和“运行独立服务”两种部署方式。先跑通默认组件，再配置自己的模型和存储；过滤和重排的实际效果取决于后端能力。

| 文档 | 内容要点 |
| --- | --- |
| [Overview](open-source/overview.mdx) | OSS 定位、默认组件和后续学习入口 |
| [Python Quickstart](open-source/python-quickstart.mdx) | 安装 Python SDK 并完成第一次记忆操作 |
| [Node Quickstart](open-source/node-quickstart.mdx) | 从 `mem0ai/oss` 使用 JavaScript / TypeScript SDK |
| [Self-Hosted Setup](open-source/setup.mdx) | 部署 REST 服务与仪表盘，创建管理员、API Key 和请求审计日志 |
| [Configuration](open-source/configuration.mdx) | 组合 LLM、embedder、vector store、reranker，并核对语言差异 |
| [Features Overview](open-source/features/overview.mdx) | 自托管功能选择与后续阅读导航 |
| [Metadata Filtering](open-source/features/metadata-filtering.mdx) | 自定义字段、比较 / 列表 / 字符串操作和嵌套逻辑 |
| [Reranker Search](open-source/features/reranker-search.mdx) | Python 与 TypeScript 的重排配置、请求开关及性能取舍 |
| [Async Memory](open-source/features/async-memory.mdx) | 异步生命周期、并发、重试和 FastAPI 接入 |
| [Multimodal Support](open-source/features/multimodal-support.mdx) | 图像 URL、Base64 与视觉模型要求 |
| [Custom Instructions](open-source/features/custom-instructions.mdx) | 在配置中约束事实提取领域与保留规则 |
| [REST API Server](open-source/features/rest-api.mdx) | 自托管端点、JWT / API Key、请求日志和实体管理 |
| [OpenAI Compatibility](open-source/features/openai-compatibility.mdx) | 复用聊天补全调用方式接入记忆；正文分别说明托管代理与 OSS 客户端 |

### 组件配置 Components（70 页）

**摘要：** 组件页主要面向 OSS。LLM 用于提取事实，embedder 将文本转成向量，vector store 保存与检索向量，reranker 对召回候选重新排序。通常只需读总览、配置参考和选中的供应商页；Python 与 TypeScript 的提供商集合可能不同。

#### LLM（19 页：总览、配置、17 个提供商页面）

- [Overview](components/llms/overview.mdx)：提供商列表与选择入口。
- [Configuration](components/llms/config.mdx)：模型、参数与配置优先级。

| 提供商 | 文档摘要 |
| --- | --- |
| [OpenAI](components/llms/models/openai.mdx) | 模型、Key 与兼容端点配置 |
| [Anthropic](components/llms/models/anthropic.mdx) | Claude 模型接入 |
| [Azure OpenAI](components/llms/models/azure-openai.mdx) | 部署名称、端点与 Azure 身份认证 |
| [AWS Bedrock](components/llms/models/aws-bedrock.mdx) | Bedrock 模型与 AWS 凭证 |
| [Google AI](components/llms/models/google-ai.mdx) | Gemini 模型与 Google Key |
| [Groq](components/llms/models/groq.mdx) | Groq 推理服务 |
| [DeepSeek](components/llms/models/deepseek.mdx) | 模型、Key 与自定义端点 |
| [MiniMax](components/llms/models/minimax.mdx) | MiniMax 模型与端点配置 |
| [Mistral AI](components/llms/models/mistral-ai.mdx) | 经文档所述适配路径使用 Mistral 模型 |
| [xAI](components/llms/models/xAI.mdx) | Grok 模型与认证配置 |
| [Sarvam AI](components/llms/models/sarvam.mdx) | Sarvam 模型与印度语言场景 |
| [Together AI](components/llms/models/together.mdx) | Together 托管推理 |
| [Ollama](components/llms/models/ollama.mdx) | 通过 Ollama 使用本地模型 |
| [LM Studio](components/llms/models/lmstudio.mdx) | 本地 OpenAI 兼容服务 |
| [vLLM](components/llms/models/vllm.mdx) | 自托管模型推理服务 |
| [LiteLLM](components/llms/models/litellm.mdx) | 通过统一适配层接入多个提供商 |
| [LangChain](components/llms/models/langchain.mdx) | 使用 LangChain 的模型封装 |

#### Embedders（13 页：总览、配置、11 个提供商页面）

- [Overview](components/embedders/overview.mdx)：嵌入模型选择与支持范围。
- [Configuration](components/embedders/config.mdx)：模型、向量维度等配置。

| 提供商 | 文档摘要 |
| --- | --- |
| [OpenAI](components/embedders/models/openai.mdx) | OpenAI 文本嵌入 |
| [Azure OpenAI](components/embedders/models/azure-openai.mdx) | Azure 部署、端点与认证 |
| [AWS Bedrock](components/embedders/models/aws-bedrock.mdx) | Bedrock 嵌入模型与 AWS 凭证 |
| [Google AI](components/embedders/models/google-ai.mdx) | Gemini 嵌入模型 |
| [Vertex AI](components/embedders/models/vertexai.mdx) | Google Cloud 嵌入与任务类型 |
| [Hugging Face](components/embedders/models/huggingface.mdx) | 使用开源模型本地生成嵌入 |
| [Ollama](components/embedders/models/ollama.mdx) | 通过 Ollama 生成本地嵌入 |
| [LM Studio](components/embedders/models/lmstudio.mdx) | 通过 LM Studio 的本地服务生成嵌入 |
| [Together AI](components/embedders/models/together.mdx) | Together 嵌入模型 |
| [LangChain](components/embedders/models/langchain.mdx) | 使用 LangChain 的嵌入封装 |
| [FastEmbed](components/embedders/models/fastembed.mdx) | 使用 ONNX 在本地生成嵌入 |

#### Vector Stores（29 页：总览、配置、27 个后端页面）

- [Overview](components/vectordbs/overview.mdx)：向量存储的选择入口。
- [Configuration](components/vectordbs/config.mdx)：连接、集合、维度与后端配置。

| 后端 | 文档摘要 |
| --- | --- |
| [Qdrant](components/vectordbs/dbs/qdrant.mdx) | 本地 / 服务端向量存储与连接配置 |
| [Chroma](components/vectordbs/dbs/chroma.mdx) | 本地或服务端向量集合 |
| [pgvector](components/vectordbs/dbs/pgvector.mdx) | PostgreSQL 中的向量检索 |
| [Milvus](components/vectordbs/dbs/milvus.mdx) | Milvus 连接与向量集合 |
| [Pinecone](components/vectordbs/dbs/pinecone.mdx) | 托管索引与命名空间 |
| [MongoDB](components/vectordbs/dbs/mongodb.mdx) | MongoDB 向量搜索 |
| [Oracle AI Vector Search](components/vectordbs/dbs/oracledb.mdx) | Oracle 向量存储与查询 |
| [Azure AI Search](components/vectordbs/dbs/azure.mdx) | Azure 托管搜索索引 |
| [Azure MySQL](components/vectordbs/dbs/azure-mysql.mdx) | Azure MySQL 中的向量存储 |
| [Redis](components/vectordbs/dbs/redis.mdx) | Redis 向量索引与连接 |
| [Valkey](components/vectordbs/dbs/valkey.mdx) | Valkey 向量存储 |
| [Elasticsearch](components/vectordbs/dbs/elasticsearch.mdx) | 稠密向量与 k-NN 检索 |
| [OpenSearch](components/vectordbs/dbs/opensearch.mdx) | OpenSearch / AOSS 向量检索 |
| [Supabase](components/vectordbs/dbs/supabase.mdx) | Supabase PostgreSQL 与 pgvector |
| [Neon](components/vectordbs/dbs/neon.mdx) | Neon PostgreSQL 与 pgvector |
| [Upstash Vector](components/vectordbs/dbs/upstash-vector.mdx) | Serverless 向量服务 |
| [Cloudflare Vectorize](components/vectordbs/dbs/vectorize.mdx) | Cloudflare 托管向量索引 |
| [Vertex AI Vector Search](components/vectordbs/dbs/vertex-ai.mdx) | Google Cloud 向量检索 |
| [Weaviate](components/vectordbs/dbs/weaviate.mdx) | Weaviate 集合与连接 |
| [FAISS](components/vectordbs/dbs/faiss.mdx) | 本地相似度检索索引 |
| [LangChain](components/vectordbs/dbs/langchain.mdx) | 通过 LangChain 向量存储适配层接入 |
| [Baidu VectorDB](components/vectordbs/dbs/baidu.mdx) | 百度 Mochow 向量数据库 |
| [Cassandra](components/vectordbs/dbs/cassandra.mdx) | 分布式数据库中的向量检索 |
| [S3 Vectors](components/vectordbs/dbs/s3-vectors.mdx) | AWS S3 Vectors 存储与检索 |
| [Databricks](components/vectordbs/dbs/databricks.mdx) | Databricks Vector Search 与 Delta 数据 |
| [Neptune Analytics](components/vectordbs/dbs/neptune-analytics.mdx) | 将 Neptune Analytics 用作向量后端；不等同于恢复 OSS 图记忆 |
| [Turbopuffer](components/vectordbs/dbs/turbopuffer.mdx) | Turbopuffer 向量服务配置 |

#### Rerankers（9 页：4 个通用页面、5 个提供商页面）

| 文档 | 内容要点 |
| --- | --- |
| [Overview](components/rerankers/overview.mdx) | 重排的作用与提供商选择 |
| [Configuration](components/rerankers/config.mdx) | 通用参数、候选数量和认证 |
| [Optimization](components/rerankers/optimization.mdx) | 候选规模、批处理、延迟与成本优化 |
| [Custom Prompts](components/rerankers/custom-prompts.mdx) | 为 LLM 重排器调整评分提示词 |
| [Cohere](components/rerankers/models/cohere.mdx) | 托管重排模型 |
| [Sentence Transformer](components/rerankers/models/sentence-transformer.mdx) | 本地 cross-encoder 重排 |
| [Hugging Face](components/rerankers/models/huggingface.mdx) | Hugging Face 模型的重排接入 |
| [LLM Reranker](components/rerankers/models/llm-reranker.mdx) | 使用语言模型对候选评分 |
| [Zero Entropy](components/rerankers/models/zero-entropy.mdx) | zerank 模型接入 |

### 框架、工具与插件 Integrations（37 页）

**摘要：** [集成总览](integrations.mdx) 负责选择接入点，下面 37 页分别讲框架、语音系统、自动化平台和宿主插件。框架集成侧重在工作流中调用记忆；原生插件还可能接入宿主生命周期，自动捕获和召回。两种方式应按各宿主能力分别阅读。

#### Agent 框架与应用开发

| 文档 | 范围 | 内容要点 |
| --- | --- | --- |
| [LangChain](integrations/langchain.mdx) | Platform | 在对话链中加入长期记忆，含旅行助手示例 |
| [LangGraph](integrations/langgraph.mdx) | Platform | 在有状态工作流中维护用户记忆，含客服示例 |
| [LangChain Tools](integrations/langchain-tools.mdx) | Platform | 将记忆操作封装为结构化工具供 Agent 调用 |
| [LlamaIndex](integrations/llama-index.mdx) | Both | 使用 Mem0 memory store，支持 ReAct 与函数调用 Agent |
| [CrewAI](integrations/crewai.mdx) | Platform | 为多 Agent 任务增加持久记忆 |
| [AutoGen](integrations/autogen.mdx) | Platform | 在协作式对话 Agent 中保存跨会话上下文 |
| [Agno](integrations/agno.mdx) | Platform | 为 Agno Agent 加入文本与图像记忆 |
| [Camel AI](integrations/camel-ai.mdx) | Both | 通过 Mem0Storage 接入持久化记忆 |
| [ChatDev](integrations/chatdev.mdx) | Platform | 在 YAML 中声明 Mem0 记忆存储 |
| [OpenAI Agents SDK](integrations/openai-agents-sdk.mdx) | Platform | 在 Agent 与多 Agent 工作流中调用记忆 |
| [Google ADK](integrations/google-ai-adk.mdx) | Platform | 为 ADK 跨会话与多 Agent 流程加入记忆 |
| [Mastra](integrations/mastra.mdx) | Platform | 通过自定义工具连接 TypeScript Agent 与 Mem0 |
| [Vercel AI SDK](integrations/vercel-ai-sdk.mdx) | Both | 使用 Mem0 Provider 接入对话应用 |
| [Vercel](integrations/vercel.mdx) | Platform | 从 Marketplace 配置账户、凭证与 Vercel 项目集成 |
| [Strands Agents](integrations/strands.mdx) | Both | 用原生 MemoryStore 在 Agent 循环中读写记忆 |

#### 编程工具与 Agent 插件

| 文档 | 范围 | 内容要点 |
| --- | --- | --- |
| [Claude Code](integrations/claude-code.mdx) | Platform | 原生插件的自动捕获、跨会话召回、搜索与技能 |
| [Claude.ai](integrations/claude-ai.mdx) | Platform | 通过远程 MCP 自定义连接器接入网页端 |
| [Cursor](integrations/cursor.mdx) | Platform | 生命周期捕获、显式召回、搜索与记忆技能 |
| [Codex](integrations/codex.mdx) | Platform | 自动捕获与召回，以及搜索工具和记忆技能 |
| [Kimi Code](integrations/kimi.mdx) | Platform | 项目记忆、生命周期钩子与工具 |
| [OpenCode](integrations/opencode.mdx) | Platform | 原生 SDK 工具、自动上下文、生命周期与技能 |
| [Antigravity](integrations/antigravity.mdx) | Platform | 完成工作后的捕获与后续显式检索 |
| [OpenClaw](integrations/openclaw.mdx) | Both | 插件中的长期记忆提取、召回与后端配置 |
| [Hermes Agent](integrations/hermes.mdx) | Both | 独立插件，可选择云端、自托管服务或进程内 OSS |
| [Pi Agent](integrations/pi-agent.mdx) | Platform | 自动捕获、回答前召回与记忆命令 |
| [DeepSeek Harness](integrations/deepseek-plugin.mdx) | Platform | 请求前召回、完整轮次捕获和原生记忆工具 |

#### 语音、自动化与可观测性

| 文档 | 范围 | 内容要点 |
| --- | --- | --- |
| [LiveKit](integrations/livekit.mdx) | Platform | 在实时语音链路中接入持久上下文 |
| [Pipecat](integrations/pipecat.mdx) | Platform | 为会话式语音 Agent 加入记忆 |
| [ElevenLabs](integrations/elevenlabs.mdx) | Platform | 在语音 Agent 中保持跨对话上下文 |
| [AWS Bedrock](integrations/aws-bedrock.mdx) | OSS | Bedrock 与 OpenSearch / AOSS 组成记忆基础设施 |
| [Dify](integrations/dify.mdx) | Platform | 在 Dify 工作流中存取记忆 |
| [Flowise](integrations/flowise.mdx) | Platform | 通过可视化节点为 chatflow 加入记忆 |
| [n8n](integrations/n8n.mdx) | Both | 社区节点、工作流读写与 AI Agent 工具 |
| [Zapier](integrations/zapier.mdx) | Both | 在 Zap 中跨应用保存与检索事实 |
| [AgentOps](integrations/agentops.mdx) | Both | 跟踪记忆操作、分析 Agent 表现与使用情况 |
| [Respan](integrations/respan.mdx) | OSS | 结合 LLM 可观测性跟踪调用与成本 |
| [Raycast](integrations/raycast.mdx) | Platform | 在桌面启动器中快速存取记忆 |

### 实战教程 Cookbooks（29 页）

**摘要：** [Cookbooks 总览](cookbooks/overview.mdx) 帮助按场景选题。教程展示完整业务流程和代码组合，适合在快速开始之后阅读；复制示例前仍需核对已安装 SDK 的版本和具体产品范围。

#### 基础组织与助手应用

| 文档 | 范围 | 内容要点 |
| --- | --- | --- |
| [Build a Companion](cookbooks/essentials/building-ai-companion.mdx) | Both | 用健身教练场景理解记忆如何让对话持续个性化 |
| [Entity Partitioning](cookbooks/essentials/entity-partitioning-playbook.mdx) | Both | 按用户、Agent、应用和会话设计隔离策略 |
| [Tag and Organize](cookbooks/essentials/tagging-and-organizing-memories.mdx) | Both | 用分类和标签组织支持数据 |
| [Export Memories](cookbooks/essentials/exporting-memories.mdx) | Both | 检索、审阅与迁移已有记忆数据 |
| [Quickstart Demo](cookbooks/companions/quickstart-demo.mdx) | Both | 最小端到端个性化助手示例 |
| [Node.js Companion](cookbooks/companions/nodejs-companion.mdx) | Both | JavaScript / TypeScript 助手实现 |
| [AI Tutor](cookbooks/companions/ai-tutor.mdx) | Both | 记住学习历史并适应学习者 |
| [Travel Assistant](cookbooks/companions/travel-assistant.mdx) | Both | 记住旅行偏好并用于后续规划 |
| [YouTube Research](cookbooks/companions/youtube-research.mdx) | Both | 浏览器扩展中的视频问答与个人上下文 |
| [Voice Companion](cookbooks/companions/voice-companion-openai.mdx) | Both | 用 OpenAI Agents SDK 构建有记忆的语音助手 |
| [Local Companion](cookbooks/companions/local-companion-ollama.mdx) | OSS | 用 Ollama 同时运行本地 LLM 与嵌入模型 |

#### 业务流程与自动化

| 文档 | 范围 | 内容要点 |
| --- | --- | --- |
| [Support Inbox](cookbooks/operations/support-inbox.mdx) | Both | 客服跨工单记忆、上下文检索与回复 |
| [Email Automation](cookbooks/operations/email-automation.mdx) | Both | 邮件的存储、分类、召回与分析 |
| [Content Writing](cookbooks/operations/content-writing.mdx) | Both | 跨草稿复用品牌语气与写作偏好 |
| [Deep Research](cookbooks/operations/deep-research.mdx) | Both | 跨会话积累研究发现与偏好 |
| [Team Task Agent](cookbooks/operations/team-task-agent.mdx) | Both | 共享项目空间中的作者归属与协作记忆 |

#### 技术栈组合

| 文档 | 范围 | 内容要点 |
| --- | --- | --- |
| [Agents SDK Tool](cookbooks/integrations/agents-sdk-tool.mdx) | Platform | 把记忆读写暴露为 OpenAI Agent 工具 |
| [OpenAI Tool Calls](cookbooks/integrations/openai-tool-calls.mdx) | Platform | 将 Mem0 接入函数调用流程 |
| [Mastra Agent](cookbooks/integrations/mastra-agent.mdx) | Platform | 用工具调用增加长期记忆 |
| [Healthcare Google ADK](cookbooks/integrations/healthcare-google-adk.mdx) | Platform | 用健康助手场景展示跨 ADK 会话的记忆 |
| [AWS Bedrock](cookbooks/integrations/aws-bedrock.mdx) | OSS | Bedrock 模型与 AOSS 向量存储的完整配置 |
| [Tavily Search](cookbooks/integrations/tavily-search.mdx) | Platform | 将实时网页搜索与个人记忆结合 |
| [Supabase Company Brain](cookbooks/integrations/supabase.mdx) | Platform | Supabase 保存业务记录，Mem0 Platform 提供共享记忆，MCP 提供访问入口 |
| [LlamaIndex ReAct](cookbooks/frameworks/llamaindex-react.mdx) | Both | 为 ReAct Agent 配置 Mem0 memory store |
| [LlamaIndex Multi-Agent](cookbooks/frameworks/llamaindex-multiagent.mdx) | Both | 多个专长 Agent 共享持久记忆的教学系统 |
| [Multimodal Retrieval](cookbooks/frameworks/multimodal-retrieval.mdx) | Both | 存储与检索视觉上下文 |
| [Eliza OS Character](cookbooks/frameworks/eliza-os-character.mdx) | Both | 为角色保持跨会话个性与记忆 |
| [Gemini 3 + MCP](cookbooks/frameworks/gemini-3-with-mem0-mcp.mdx) | Platform | 通过 Mem0 MCP 给 Gemini Agent 增加记忆 |

### REST API Reference（52 页，另有总入口）

**摘要：** [API Reference 总入口](api-reference.mdx) 说明托管 REST API 的认证和资源分类。下列参考以 Platform 为范围，适合查请求、响应与状态；自托管服务请使用 [OSS REST API](open-source/features/rest-api.mdx)，其路径与鉴权模型不同。完整接口定义见 [openapi.json](openapi.json)。

#### 记忆操作（13 页）

| 文档 | 内容要点 |
| --- | --- |
| [Add Memories](api-reference/memory/add-memories.mdx) | 提交消息 / 事实、附带元数据并进入异步处理 |
| [Search Memories](api-reference/memory/search-memories.mdx) | 混合检索、过滤、排序与请求参数 |
| [Get Memories](api-reference/memory/get-memories.mdx) | 分页列举符合过滤条件的记忆 |
| [Get Memory](api-reference/memory/get-memory.mdx) | 按 ID 读取一条记忆 |
| [Update Memory](api-reference/memory/update-memory.mdx) | 修改文本、元数据、时间或过期日期 |
| [Delete Memory](api-reference/memory/delete-memory.mdx) | 按 ID 删除 |
| [Delete Memories](api-reference/memory/delete-memories.mdx) | 按范围 / 过滤条件清理记忆 |
| [Batch Update](api-reference/memory/batch-update.mdx) | 批量更新 |
| [Batch Delete](api-reference/memory/batch-delete.mdx) | 批量删除 |
| [Memory History](api-reference/memory/history-memory.mdx) | 读取单条记忆的变更历史 |
| [Feedback](api-reference/memory/feedback.mdx) | 提交结果质量反馈 |
| [Create Memory Export](api-reference/memory/create-memory-export.mdx) | 提交结构化导出任务 |
| [Get Memory Export](api-reference/memory/get-memory-export.mdx) | 读取导出结果 |

#### 事件与实体（4 页）

| 文档 | 内容要点 |
| --- | --- |
| [Get Events](api-reference/events/get-events.mdx) | 查询组织 / 项目的操作事件 |
| [Get Event](api-reference/events/get-event.mdx) | 检查异步任务状态与详细载荷 |
| [Get Users](api-reference/entities/get-users.mdx) | 列举项目中的用户等实体 |
| [Delete User](api-reference/entities/delete-user.mdx) | 按实体类型与 ID 删除实体及关联记忆 |

#### Profiles（5 页）

| 文档 | 内容要点 |
| --- | --- |
| [Get Profile](api-reference/profiles/get-profile.mdx) | 读取画像及生成状态 |
| [Get Profile Settings](api-reference/profiles/get-profile-settings.mdx) | 读取 Schema、提取指令与开关 |
| [Update Profile Settings](api-reference/profiles/update-profile-settings.mdx) | 修改项目的画像生成设置 |
| [Generate Profiles](api-reference/profiles/generate-profiles.mdx) | 触发单实体或抽样生成 |
| [Get Generation Job](api-reference/profiles/get-profile-job.mdx) | 检查生成进度与终态 |

#### 组织与项目（18 页）

| 文档 | 内容要点 |
| --- | --- |
| [Organizations & Projects](api-reference/organizations-projects.mdx) | 组织、项目与多租户隔离的整体关系 |
| [Create Organization](api-reference/organization/create-org.mdx) | 创建组织 |
| [Get Organizations](api-reference/organization/get-orgs.mdx) | 列举组织 |
| [Get Organization](api-reference/organization/get-org.mdx) | 读取组织详情 |
| [Get Organization Members](api-reference/organization/get-org-members.mdx) | 列举组织成员 |
| [Add Organization Member](api-reference/organization/add-org-member.mdx) | 添加组织成员并指定角色 |
| [Update Organization Member](api-reference/organization/update-org-member.mdx) | 修改组织成员角色 |
| [Remove Organization Member](api-reference/organization/remove-org-member.mdx) | 移除组织成员 |
| [Delete Organization](api-reference/organization/delete-org.mdx) | 删除组织及关联资源 |
| [Create Project](api-reference/project/create-project.mdx) | 在组织中创建项目 |
| [Get Projects](api-reference/project/get-projects.mdx) | 列举项目 |
| [Get Project](api-reference/project/get-project.mdx) | 读取项目详情 |
| [Update Project](api-reference/project/update-project.mdx) | 修改项目名称与配置 |
| [Get Project Members](api-reference/project/get-project-members.mdx) | 列举项目成员 |
| [Add Project Member](api-reference/project/add-project-member.mdx) | 添加项目成员并指定角色 |
| [Update Project Member](api-reference/project/update-project-member.mdx) | 修改项目成员角色 |
| [Remove Project Member](api-reference/project/remove-project-member.mdx) | 移除项目成员 |
| [Delete Project](api-reference/project/delete-project.mdx) | 删除项目及关联数据 |

#### Dream（8 页）

| 文档 | 内容要点 |
| --- | --- |
| [Get Dream Configuration](api-reference/dream/get-dream-config.mdx) | 读取项目综合记忆配置和套餐权限 |
| [Update Dream Configuration](api-reference/dream/update-dream-config.mdx) | 开关 Synthesis 或修改模式 |
| [Get Dream Stats](api-reference/dream/get-dream-stats.mdx) | 读取生命周期与综合记忆统计 |
| [Get Dream Activity](api-reference/dream/get-dream-activity.mdx) | 查看 Supersede / Merge 活动 |
| [Get Dream Runs](api-reference/dream/get-dream-runs.mdx) | 列举综合记忆运行批次 |
| [Get Memories in a Run](api-reference/dream/get-dream-run-memories.mdx) | 分页读取一次运行生成的记忆 |
| [Get Memory Sources](api-reference/dream/get-dream-memory-sources.mdx) | 追溯综合记忆所依据的来源 |
| [Preview Dream Scope](api-reference/dream/dream-preview.mdx) | 预览会被分析的范围，不写入数据 |

#### Webhooks（4 页）

| 文档 | 内容要点 |
| --- | --- |
| [Create Webhook](api-reference/webhook/create-webhook.mdx) | 注册回调地址与订阅 |
| [Get Webhook](api-reference/webhook/get-webhook.mdx) | 读取回调配置 |
| [Update Webhook](api-reference/webhook/update-webhook.mdx) | 更新地址或事件订阅 |
| [Delete Webhook](api-reference/webhook/delete-webhook.mdx) | 停止并删除回调配置 |

### 迁移、版本与贡献

**摘要：** 迁移指南用于识别破坏性变化并规划数据迁移与回滚；变更记录用于追踪发布内容；贡献指南和模板用于维护代码与文档。

| 文档 | 范围 | 内容要点 |
| --- | --- | --- |
| [Platform v2 → v3](migration/platform-v2-to-v3.mdx) | Platform | ADD-only、混合检索、内置图、新端点、参数与响应格式变化 |
| [OSS v2 → v3](migration/oss-v2-to-v3.mdx) | OSS | 参数位置与命名、默认值、依赖、实体匹配及移除外部图集成 |
| [OSS → Platform](migration/oss-to-platform.mdx) | Both | 导入数据、替换初始化和检索调用、验证与回滚 |
| [pgvector Image Upgrade](migration/server-pgvector-upgrade.mdx) | OSS | 数据备份、容器镜像迁移、恢复与验证 |
| [Highlights](changelog/highlights.mdx) | Both | 主要产品发布与里程碑 |
| [Platform Changelog](changelog/platform.mdx) | Platform | 托管后端、仪表盘、计费与基础设施变化 |
| [SDK & Tools Changelog](changelog/sdk.mdx) | Both | Python / TypeScript SDK、CLI 与插件的变化 |
| [Development](contributing/development.mdx) | Both | 开发环境、代码贡献与验证流程 |
| [Documentation](contributing/documentation.mdx) | Both | 文档贡献、预览与写作流程 |
| [Contribution Hub](platform/contribute.mdx) | Platform 文档入口 | 共享写作方法、模板与贡献清单 |

### 写作模板（12 页）

这些文件是维护文档的脚手架，适合新增或重写页面时参考。

| 模板 | 用途 |
| --- | --- |
| [Section Overview](templates/section_overview_template.mdx) | 栏目首页、卡片导航与后续入口 |
| [Quickstart](templates/quickstart_template.mdx) | 从准备环境到第一次成功调用 |
| [Concept Guide](templates/concept_guide_template.mdx) | 解释术语、原理与概念模型 |
| [Feature Guide](templates/feature_guide_template.mdx) | 说明功能的适用场景、配置与验证 |
| [Operation Guide](templates/operation_guide_template.mdx) | 说明单个操作的流程与注意点 |
| [Integration Guide](templates/integration_guide_template.mdx) | 记录第三方接入方式 |
| [Cookbook](templates/cookbook_template.mdx) | 编写完整业务场景与示例 |
| [API Reference](templates/api_reference_template.mdx) | 描述 API 请求、响应与错误 |
| [Parameters Reference](templates/parameters_reference_template.mdx) | 列出字段、默认值与示例载荷 |
| [Migration Guide](templates/migration_guide_template.mdx) | 规划迁移、执行、验证与回滚 |
| [Release Notes](templates/release_notes_template.mdx) | 编写发布摘要与行动入口 |
| [Troubleshooting](templates/troubleshooting_playbook_template.mdx) | 按症状组织诊断与修复流程 |

### 页面复用片段（4 个文件）

| 文件 | 用途 |
| --- | --- |
| [Async Memory Add](<_snippets/async-memory-add.mdx>) | 关于后台异步写入的提示，包含历史生效日期 |
| [Get Help](<_snippets/get-help.mdx>) | 社区、问题反馈与支持入口 |
| [Star on GitHub](<_snippets/star-on-github.mdx>) | OSS 页面复用的 GitHub 提示组件 |
| [Blank Notification](<_snippets/blank-notif.mdx>) | 当前为空的通知占位片段 |

## 阅读时需要留意的差异

以下是理解当前文档时最容易混淆的边界；遇到不同页面口径不一致时，应先确认产品、语言和版本，再以对应功能页、迁移指南与实际 SDK 签名核对。

| 容易混淆的点 | 阅读提示 | 对照文档 |
| --- | --- | --- |
| 自动新增与显式修改 | 新算法提取路径是 ADD-only；更正和移除已有记录有独立的 `update` / `delete` 操作。平台 Dream 另有生命周期处理 | [原理](core-concepts/how-it-works.mdx)、[Dream](platform/features/dream.mdx) |
| 实体范围与文本中的实体 | `user_id` 等范围标识控制记忆归属；文本中抽取的人物、组织等实体用于关联和排序 | [范围](platform/features/entity-scoped-memory.mdx)、[图记忆](platform/features/graph-memory.mdx) |
| Platform 与 OSS 的图能力 | 新版 Platform 内置图记忆；OSS 保留实体匹配，已移除旧版外部图存储集成 | [产品对比](platform/platform-vs-oss.mdx)、[OSS 迁移](migration/oss-v2-to-v3.mdx) |
| 查询参数位置 | 新版 `search` / `get_all` 的实体标识放在 `filters` 中；写入与范围删除的参数组织另看对应 SDK | [搜索](core-concepts/memory-operations/search.mdx)、[迁移](migration/oss-v2-to-v3.mdx) |
| Python 与 TypeScript 命名 | Python 常见 `top_k`，TypeScript 常见 `topK`；不要机械转换所有键，过滤对象中的实体字段仍有 `user_id` 等约定 | [OSS 配置](open-source/configuration.mdx)、[Platform 迁移](migration/platform-v2-to-v3.mdx) |
| 异步客户端与后台写入 | `AsyncMemoryClient` / `AsyncMemory` 解决调用方的非阻塞 I/O；平台写入排队处理的完成状态通过事件等机制确认 | [异步客户端](platform/features/async-client.mdx)、[新增 API](api-reference/memory/add-memories.mdx)、[事件](api-reference/events/get-event.mdx) |
| 过期、衰减、删除 | 过期隐藏默认搜索 / 列表结果，按 ID 仍可读取；衰减只改排序；删除移除数据。过期同时适用于 Platform 与 OSS | [过期](platform/features/memory-expiration.mdx)、[衰减](platform/features/memory-decay.mdx)、[删除](core-concepts/memory-operations/delete.mdx) |
| Dream 的默认读取 | 默认包含 active 与 superseded，隐藏 merged；只要当前事实时阅读 `latest_only`，查看合并记录时阅读 `include_merged` | [Dream](platform/features/dream.mdx) |
| Dream 综合与范围限制 | Synthesis 是有开关和资格要求的后台过程，仅处理启用后、仅带 `user_id` 范围的符合条件记忆；不能理解为所有记忆都会立即综合 | [Dream](platform/features/dream.mdx) |
| Profiles 的可用性 | 功能正文标注 Beta、按组织申请开通；读取需检查状态，不能只根据“已有记忆”推断画像已生成 | [Profiles](platform/features/user-profiles.mdx) |
| 过滤语法相似但能力不同 | Platform 有字段和操作符约束；OSS 的实际支持还取决于向量存储。概览中的简化描述应结合功能页阅读 | [平台过滤](platform/features/v2-memory-filters.mdx)、[OSS 过滤](open-source/features/metadata-filtering.mdx) |
| SDK 自托管与服务套件 | 产品对比页写 OSS 不含 Web dashboard；自托管部署页已描述配套仪表盘。部署服务时优先阅读专门的部署页，并核对目标版本 | [产品对比](platform/platform-vs-oss.mdx)、[自托管部署](open-source/setup.mdx) |
| 目录名与实际适用范围 | 过期页虽然在 `platform/`，也适用于 OSS；OpenAI 兼容页在 `open-source/`，正文同时包含托管代理说明 | [过期](platform/features/memory-expiration.mdx)、[OpenAI 兼容](open-source/features/openai-compatibility.mdx) |
| 基准结果与应用表现 | 评估页的准确率依赖数据集、检索预算、模型与功能组合；迁移页可能保留较早一轮结果，比较前先统一评测条件 | [评估](core-concepts/memory-evaluation.mdx)、[迁移](migration/oss-v2-to-v3.mdx) |

## 文档维护入口

| 文件 / 目录 | 作用 |
| --- | --- |
| [docs.json](docs.json) | Mintlify 站点导航、栏目与页面编排 |
| [llms.txt](llms.txt) | 面向 Agent 的英文问题路由索引，带 Platform / OSS / Both 标记 |
| [openapi.json](openapi.json) | 托管 REST API 的结构化定义 |
| [AGENTS.md](AGENTS.md) | 文档修改规范、页面注册与索引检查要求 |
| [README.md](README.md) | 当前目录说明与本中文索引入口；原文仍含 Starter Kit 的历史说明 |
| [文档贡献指南](contributing/documentation.mdx) | 写作与本地预览流程 |
| [写作模板](templates/) | 各类页面的结构模板 |
| [_snippets](<_snippets/>) | 多页复用的提示与帮助组件 |
| [images](images/) | 页面引用的图片资源 |

本文件用于仓库内阅读，以 `.md` 保存。新增用于站点发布的 `.mdx` 页面时，需要同时更新 `docs.json` 与 `llms.txt`；具体规则见 [文档规范](AGENTS.md)。
