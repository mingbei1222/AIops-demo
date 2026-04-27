# 智能客服系统 — 产品需求文档（PRD）

> 版本：V1 / MVP — 2026-04-11

---

## 一、背景与调研结论

### 1.1 产品背景

企业内部员工在工作中遇到 IT 问题（硬件故障/维修/申请、软件故障/维修/申请）和权限问题（软件/硬件/网络/其他权限）时，当前依赖工单系统或人工客服沟通，响应慢、重复问题多。本系统通过 RAG（检索增强生成）技术，让 AI 优先自动回答员工问题，解决不了再转人工坐席，目标自助解决率 ≥ 70%。

### 1.2 竞品调研摘要（阶段 R）

| 竞品 | 可借鉴点 |
|------|---------|
| 瓴羊 Quick Service（阿里云） | 三栏坐席工作台、AI 建议悬浮在输入框上方、工单状态颜色标记 |
| Zendesk Agent Workspace | 三栏布局（工单列表/对话/信息面板）、AI 辅助嵌入工作流、Context Panel Tab 切换 |

**选定方案**：方案 B — 专业工作台型（Zendesk 风格），坐席端三栏布局，员工端双栏布局。

---

## 二、Mission / Persona / 版本规划

### 2.1 Mission

为企业内部员工提供 AI 优先的智能客服支持，通过 RAG 链路实现 7×24 小时自助答疑，降低人工坐席压力，目标自助解决率 ≥ 70%。

### 2.2 Persona

| 角色 | 画像 |
|------|------|
| **员工（employee）** | 遇到 IT 设备/软件/权限问题，希望立刻得到答案，不想等待也不想打电话 |
| **坐席（agent）** | 专职处理员工转来的复杂工单，需要 AI 辅助提效，减少重复查文档 |
| **管理员（admin）** | 维护知识库质量，管理账号，通过数据看板评估系统效果 |

### 2.3 版本规划

**V1 / MVP — 全部 8 个模块：**

| 模块 | 名称 | 进入 MVP 的理由 |
|------|------|---------------|
| M1 | 用户认证 | 基础设施，无依赖，最先做 |
| M2 | AI 智能问答 | 产品核心价值，验证 RAG 链路 |
| M3 | 对话历史 | 员工端核心体验 |
| M4 | 转人工 & 工单创建 | 连通员工端与坐席端 |
| M5 | 坐席工作台 | 有工单必须有处理能力 |
| M6 | 知识库管理 | AI 回答的数据来源 |
| M7 | 用户管理 | 三角色系统需要创建账号 |
| M8 | 数据统计 | 验收指标（自助率统计） |

**V2+ 延后功能：**
- 密码找回 / 邮件验证
- 批量导入用户（Excel）
- 报表导出（Excel/PDF）
- 工单转派（坐席间流转）
- 工单内部备注（仅坐席可见）
- 消息通知（钉钉/企业微信推送）
- 知识库文档版本管理
- 坐席绩效排名

---

## 三、主功能清单与定义

### M1：用户认证

| 项 | 说明 |
|----|------|
| 做什么 | 注册（用户名/密码/角色）、登录、JWT Token 签发、角色鉴权 |
| 不做什么 | 不做第三方登录、不做找回密码、不做头像上传 |
| 完成标准 | 注册后能以对应角色登录，不同角色只看到权限范围内的页面 |
| 依赖 | 无 |

**角色权限矩阵：**

| 页面 | 员工 | 坐席 | 管理员 |
|------|------|------|--------|
| 员工端 | ✓ | ✗ | ✗ |
| 坐席端 | ✗ | ✓ | ✗ |
| 知识库 | ✗ | ✗ | ✓ |
| 数据统计 | ✗ | ✗ | ✓ |
| 用户管理 | ✗ | ✗ | ✓ |

### M2：AI 智能问答

| 项 | 说明 |
|----|------|
| 做什么 | 员工提问 → QA 库直接匹配（≥0.8）→ 两级意图识别（先关键词后LLM）→ 模糊则反问/清晰则改写 → 向量+关键词混合召回(RRF) → 重排 → LLM 流式生成回答（附引用来源） |
| 不做什么 | 不做多模态、不做主动推送 |
| 完成标准 | 员工发送消息后，AI 以流式气泡回答，底部展示引用的知识来源片段 |
| 依赖 | M6（知识库）、M1（登录身份） |

**意图识别体系（详见 `.output/data-system.json`）：**
- 一级意图：`IT问题` / `权限问题`
- 二级意图（IT问题）：硬件故障、硬件维修、硬件申请、软件故障、软件维修、软件申请
- 二级意图（权限问题）：软件权限、硬件权限、网络权限、其他权限
- 识别方式：优先关键词规则匹配 → 未命中则 LLM prompt 输出 JSON
- 输出格式：`{"intent_level1": "...", "intent_level2": "...", "is_ambiguous": true/false, "clarification_question": "..."}`

**记忆机制：**
- 长期记忆：每轮对话提取 `部门`/`岗位`/`常问领域` 存入 SQLite 用户表
  - 常问领域通过关键词规则提取（详见 `data-system.json` → `profile_extraction`）
  - 领域枚举：邮件与账号 / 网络接入 / 软件使用 / 硬件设备
- 短期记忆：当前对话最近 3 轮（6 条消息）

**改写模板（详见 `data-system.json` → `query_rewrite`）：**
```
## 意图
一级：{intent_level1}
二级：{intent_level2}

## 用户画像
{memory_part}

## 最近对话
{history_part}

## 当前问题
{message}
```

### M3：对话历史

| 项 | 说明 |
|----|------|
| 做什么 | 展示历史对话列表（时间倒序）、查看完整对话、进行中可继续发消息、已结束只读、按关键词搜索、删除对话 |
| 不做什么 | 不做导出 |
| 完成标准 | 员工可搜索/查看/继续/删除对话；已结束工单输入框不可编辑 |
| 依赖 | M1、M2 |

**删除规则：** 已转人工且工单仍在处理中的对话不可删除。

### M4：转人工 & 工单创建

| 项 | 说明 |
|----|------|
| 做什么 | 员工点「转人工」→ 创建工单（状态=待处理）→ 通知坐席端；员工点「结束对话」→ 标记 AI 已解决 |
| 不做什么 | 不做自动转人工、不做工单优先级、不做指定坐席 |
| 完成标准 | 点击转人工后坐席端立即出现新工单；点结束对话后对话只读 |
| 依赖 | M1、M2、M3 |

### M5：坐席工作台

| 项 | 说明 |
|----|------|
| 做什么 | 三栏：左侧工单列表（Tab：待处理/处理中/已结束）→ 中间对话区 → 右侧信息面板（Tab：AI辅助/填单分类/用户信息）；接单、回复（实时同步到员工端）、AI辅助回答、填单分类、结束工单 |
| 不做什么 | 不做工单转派、不做坐席协作、不做 SLA、不做内部备注 |
| 完成标准 | 坐席选中工单后在一屏内完成全部操作，无需切页面 |
| 依赖 | M1、M4、M2（AI辅助复用 RAG 链路） |

**填单分类（基于意图映射，详见 `data-system.json` → `ticket_category_mapping`）：**

| 二级意图 | 映射分类 |
|---------|---------|
| 硬件故障、硬件维修、软件故障、软件维修 | 故障类 |
| 硬件申请、软件申请 | 流程类 |
| 软件权限、硬件权限、网络权限、其他权限 | 权限类 |
| 通用咨询 | 咨询类 |

分类枚举值：`故障类` / `流程类` / `权限类` / `咨询类`

坐席可手动选择分类，系统也可根据意图识别结果自动推荐分类。

**AI 辅助流程：** 坐席点击「AI 辅助」→ 后端走 RAG → 结果展示在右侧面板 → 点击「采用」填入输入框 → 可编辑后发送（system prompt 详见 `data-system.json` → `ticket_smart_reply`）

### M6：知识库管理

| 项 | 说明 |
|----|------|
| 做什么 | 上传 MD → 四路入库：① 切片→向量化→向量库 ② 切片→关键词库 ③ 切片→元数据库 ④ LLM 抽取 QA 对→QA库；展示文件列表及入库进度 |
| 不做什么 | 不做在线编辑、不做非 MD 格式、不做版本管理 |
| 完成标准 | 上传 MD 后显示入库进度，完成后员工提问能检索到该文档内容 |
| 依赖 | M1 |

### M7：用户管理

| 项 | 说明 |
|----|------|
| 做什么 | 用户列表（按角色筛选）、创建用户（指定角色）、启用/禁用 |
| 不做什么 | 不做批量导入、不做组织架构、不做权限细分 |
| 完成标准 | 管理员创建坐席账号后，该账号立即可登录坐席端 |
| 依赖 | M1 |

### M8：数据统计

| 项 | 说明 |
|----|------|
| 做什么 | 指标卡片（自助解决率/转人工率/总对话数/工单量）+ 趋势折线图 + 分类分布饼图 + 平均处理时长；按时间范围筛选 |
| 不做什么 | 不做实时大屏、不做导出报表、不做坐席绩效 |
| 完成标准 | 管理员进入统计页看到指标和图表，切换时间范围数据刷新 |
| 依赖 | M1、M2、M4、M5 |

---

## 四、页面清单与跳转

### 4.1 页面清单

| # | 页面名称 | 路由 | 承载模块 | 访问角色 |
|---|---------|------|---------|---------|
| P1 | 登录 / 注册页 | `/login` `/register` | M1 | 未登录用户 |
| P2 | 员工端 | `/employee` | M2 M3 M4 | 员工 |
| P3 | 坐席端 | `/agent` | M5 | 坐席 |
| P4 | 知识库页 | `/admin/knowledge` | M6 | 管理员 |
| P5 | 用户管理页 | `/admin/users` | M7 | 管理员 |
| P6 | 数据统计页 | `/admin/statistics` | M8 | 管理员 |

### 4.2 跳转逻辑

```
未登录 → 访问任意页面 → 重定向到 /login

登录成功 → 按角色自动跳转：
  员工   → /employee
  坐席   → /agent
  管理员 → /admin/knowledge

管理员内部（侧边栏切换）：
  知识库 ↔ 用户管理 ↔ 数据统计
```

### 4.3 页面布局概述

**P1 — 登录/注册页：** 居中卡片布局，登录表单 + 注册入口

**P2 — 员工端（双栏）：**
- 左侧：搜索框 + 新建对话按钮 + 对话历史列表
- 右侧：对话窗口（消息气泡 + AI 引用来源卡片 + 底部输入区）
- 输入区按钮：发送 / 结束对话 / 转人工
- 已转人工：对话顶部显示工单状态条（待处理→处理中→已结束），坐席回复出现在同一对话中
- 已结束：输入区变为只读提示条

**P3 — 坐席端（三栏）：**
- 左栏：工单列表（Tab：待处理/处理中/已结束）
- 中栏：对话区（员工↔AI历史 + 坐席回复，消息流从上到下）
- 右栏：信息面板（Tab：AI辅助 / 填单分类 / 用户信息）
- 顶部操作栏：接单 / 结束工单

**P4 — 知识库页：**
- 上传区域（拖拽或点击选择 MD 文件）
- 文件列表（文件名/上传时间/状态/入库进度）

**P5 — 用户管理页：**
- 用户列表表格（用户名/角色/状态/创建时间）
- 角色筛选 + 创建用户弹窗 + 启用/禁用操作

**P6 — 数据统计页：**
- 顶部时间范围选择器
- 指标卡片区（4 张卡片）
- 图表区（趋势折线图 + 分类饼图 + 平均时长）

---

## 五、关键技术链路

### 5.1 RAG 检索生成链路（M2 + M5 AI辅助共用）

```
Query 输入
  → 向量化（百炼 text-embedding-v3）
  → QA 库余弦匹配：≥0.8 直接返回 Answer
  → 两级意图识别（详见 data-system.json）：
      1. 关键词规则优先匹配（keyword_fallback_rules）
      2. 未命中 → LLM prompt 输出 JSON
         {"intent_level1": "IT问题|权限问题",
          "intent_level2": "具体二级意图",
          "is_ambiguous": true/false,
          "clarification_question": "..."}
    → is_ambiguous=true：返回 clarification_question 反问用户
    → is_ambiguous=false：用改写模板（query_rewrite.template）结合长短期记忆改写 Query
      → 向量召回（SQLite BLOB + Python 余弦）Top-K
      → 关键词召回（SQLite FTS5）Top-K
      → RRF 混合融合
      → 百炼 gte-rerank 重排 Top-N
      → LLM 流式生成回答（system prompt 见 answer_generation，附引用来源）
```

### 5.2 知识库入库链路（M6）

```
上传 MD → 按标题层级切片（>512 tokens 再拆段落）
  → ① 向量库：百炼 embedding → SQLite BLOB
  → ② 关键词库：SQLite FTS5
  → ③ 元数据库：标题/层级/字符数/文件名/时间
  → ④ QA库：LLM 抽取 Q-A 对 → Q 向量化 → SQLite
  → 前端实时进度更新
```

### 5.3 实时消息同步

- 技术方案：SSE（Server-Sent Events）
- 员工端建立 SSE 长连接，订阅自己的消息频道
- 坐席发消息 → 后端推送到员工端 SSE
- 工单状态变更同样走 SSE 推送

---

## 六、数据契约

### 6.1 业务实体

#### 用户（User）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | int | 主键 |
| username | string | 唯一 |
| hashed_password | string | bcrypt 哈希 |
| role | enum | `employee` / `agent` / `admin` |
| is_active | bool | 启用/禁用 |
| department | string? | 长期记忆：部门 |
| position | string? | 长期记忆：岗位 |
| frequent_topics | JSON? | 长期记忆：常问领域数组（枚举值：邮件与账号/网络接入/软件使用/硬件设备，由关键词规则提取） |
| created_at | datetime | 创建时间 |

#### 对话（Conversation）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | int | 主键 |
| user_id | int | FK → User |
| title | string | 第一条消息前20字 |
| status | enum | `active` / `transferred` / `closed` |
| created_at | datetime | |
| updated_at | datetime | |

#### 消息（Message）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | int | 主键 |
| conversation_id | int | FK → Conversation |
| role | enum | `user` / `assistant` / `agent` |
| content | text | |
| sources | JSON? | 引用来源数组 |
| intent_result | JSON? | 意图识别结果（仅 role=user 时，记录本轮识别的 intent_level1/level2/is_ambiguous） |
| created_at | datetime | |

#### 工单（Ticket）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | int | 主键 |
| conversation_id | int | FK → Conversation（1:1） |
| employee_id | int | FK → User |
| agent_id | int? | FK → User，接单后赋值 |
| status | enum | `pending` / `processing` / `closed` |
| category | enum? | 填单分类，可空 |
| intent_level1 | string? | 一级意图（AI 识别结果） |
| intent_level2 | string? | 二级意图（AI 识别结果） |
| created_at | datetime | |
| closed_at | datetime? | |

**分类枚举值（基于意图映射）：** `故障类` / `流程类` / `权限类` / `咨询类`

**意图→分类映射（详见 `data-system.json` → `ticket_category_mapping`）：**
- 硬件故障/硬件维修/软件故障/软件维修 → 故障类
- 硬件申请/软件申请 → 流程类
- 软件权限/硬件权限/网络权限/其他权限 → 权限类
- 通用咨询 → 咨询类

#### 文档（Document）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | int | 主键 |
| filename | string | |
| status | enum | `processing` / `completed` / `failed` |
| uploaded_at | datetime | |

#### 切片（Chunk）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | int | 主键 |
| document_id | int | FK → Document |
| content | text | |
| heading_path | string | 标题路径 |
| embedding | BLOB | 向量 |
| token_count | int | |
| created_at | datetime | |

#### QA 对（QAPair）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | int | 主键 |
| document_id | int | FK → Document |
| question | text | |
| answer | text | |
| q_embedding | BLOB | 问题向量 |

### 6.2 统一响应格式

```json
// 成功
{"code": 200, "message": "success", "data": { ... }}

// 错误
{"code": 400, "message": "参数错误", "data": null}

// 分页
{"code": 200, "data": {"items": [...], "total": 100, "page": 1, "page_size": 20}}

// 流式（SSE）
data: {"delta": "文字片段", "done": false}
data: {"delta": "", "done": true, "sources": [...]}
```

### 6.3 AI 系统配置（完整定义见 `.output/data-system.json`）

| 配置项 | 用途 | 关键内容 |
|--------|------|---------|
| `intent_recognition.system_prompt` | 意图识别 LLM 提示词 | 两级意图体系（IT问题 6 个二级 + 权限问题 4 个二级） |
| `intent_recognition.keyword_fallback_rules` | 关键词优先匹配规则 | 10 组关键词→意图映射，LLM 调用前先走规则 |
| `intent_recognition.fallback` | 模糊兜底 | 检测模糊关键词（"帮我看看"等）→ 返回标准追问 |
| `query_rewrite.template` | 改写模板 | 注入意图+用户画像+历史对话+当前问题 |
| `profile_extraction.issue_domain_rules` | 用户画像提取 | 4 个领域（邮件与账号/网络接入/软件使用/硬件设备）关键词规则 |
| `answer_generation.system_prompt` | 生成回答提示词 | 简洁、可执行、分步骤，信息不足要明确指出 |
| `answer_generation.no_document_fallback` | 无知识兜底话术 | 引导补充信息或转人工 |
| `ticket_smart_reply.system_prompt` | 坐席 AI 辅助提示词 | 输出适合坐席直接发送的回复 |
| `ticket_smart_reply.fallback_*` | 坐席辅助兜底模板 | 有/无历史消息两种排查引导模板 |
| `ticket_category_mapping` | 意图→工单分类映射 | 10 个二级意图 → 4 大分类 |

### 6.4 HTTP 状态码

| 状态码 | 含义 |
|--------|------|
| 200 | 成功 |
| 400 | 参数错误 |
| 401 | 未认证 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

---

## 七、技术选型

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + TypeScript + Pinia + Vue Router |
| 后端 | Python 3.11+ / FastAPI / PyCore |
| 数据库 | SQLite（全部：业务数据 + 向量库 + 关键词库 + 元数据库 + QA库） |
| LLM | 百炼（意图识别、改写、生成、QA 抽取、坐席辅助），所有 prompt 定义见 `data-system.json` |
| Embedding | 百炼 text-embedding-v3 |
| Reranker | 百炼 gte-rerank |
| 关键词检索 | SQLite FTS5 |
| 向量存储 | SQLite BLOB + Python 余弦相似度 |
| 实时推送 | SSE（Server-Sent Events） |
| 认证 | JWT |
| 密码哈希 | bcrypt |


---

## 八、技术架构蓝图

### 8.1 目录结构

```
cus_ser/
├── frontend/                    # Vue 3 + TypeScript
│   ├── src/
│   │   ├── views/               # 页面组件（Login / Employee / Agent / Admin）
│   │   ├── components/          # 通用组件（ChatBubble / TicketCard / StatusBadge …）
│   │   ├── stores/              # Pinia（auth / conversation / ticket / knowledge）
│   │   ├── router/              # Vue Router（角色守卫）
│   │   ├── api/                 # Axios 封装 + SSE 客户端
│   │   └── mocks/               # Mock 数据（格式严格对齐 api-contracts.md）
│   └── vite.config.ts
│
├── backend/                     # FastAPI + PyCore
│   ├── app/
│   │   ├── api/                 # 路由层（auth / conversations / tickets / knowledge / users / stats）
│   │   ├── services/            # 业务层（rag_service / ingest_service / sse_service …）
│   │   ├── models/              # SQLAlchemy ORM 模型
│   │   ├── schemas/             # Pydantic 请求/响应 Schema
│   │   ├── core/                # JWT / 配置 / 依赖注入
│   │   └── db/                  # 数据库初始化 + Session
│   ├── main.py
│   └── requirements.txt
│
└── .output/
    ├── PRD.md
    ├── api-contracts.md
    ├── Plan.md
    ├── data-system.json
    └── prototypes/
        └── 智能客服原型.pen
```

### 8.2 分层架构

```
前端 (Vue 3)
  ├── Router Guard（JWT 校验 + 角色跳转）
  ├── Pinia Store（auth、conversation、ticket、knowledge、stats）
  ├── API Layer（axios instance，统一拦截 401/403）
  └── SSE Client（员工端 & 坐席端长连接）

后端 (FastAPI)
  ├── 路由层 /api/…        （鉴权依赖注入、请求校验）
  ├── 服务层
  │   ├── RagService        （意图→改写→召回→重排→生成）
  │   ├── IngestService     （4路入库 Pipeline）
  │   └── SSEService        （asyncio Queue 广播）
  └── 数据层
      ├── SQLAlchemy ORM    （User / Conversation / Message / Ticket / Document / Chunk / QAPair）
      └── SQLite            （统一数据库文件 app.db）
```

---

## 九、核心流程图

### 9.1 用户登录 & 路由守卫

```mermaid
sequenceDiagram
    participant C as 浏览器
    participant F as Frontend Router
    participant B as Backend

    C->>F: 访问任意页面
    F->>F: 检查 localStorage token
    alt token 不存在 / 过期
        F-->>C: 重定向 /login
        C->>B: POST /api/auth/login
        B-->>C: 200 {access_token, user.role}
        C->>F: 存 token，按角色跳转
    else token 有效
        F->>F: 验证角色权限
        F-->>C: 渲染目标页面
    end
```

### 9.2 AI 智能问答（RAG 主链路）

```mermaid
sequenceDiagram
    participant E as 员工端
    participant B as Backend
    participant DB as SQLite
    participant LLM as 百炼 LLM

    E->>B: POST /api/conversations/{id}/messages
    B->>DB: QA库向量匹配 ≥ 0.8?
    alt 命中 QA
        B-->>E: SSE stream（直接返回 QA Answer）
    else 未命中
        B->>B: 关键词规则意图匹配
        alt 未命中关键词规则
            B->>LLM: 意图识别 prompt
            LLM-->>B: {intent_level1, intent_level2, is_ambiguous}
        end
        alt is_ambiguous = true
            B-->>E: SSE stream（反问追问）
        else is_ambiguous = false
            B->>DB: 读取长期记忆（用户画像）
            B->>B: 改写 Query（注入意图+记忆+历史3轮）
            B->>DB: 向量召回 Top-K + FTS5 关键词召回 Top-K
            B->>B: RRF 混合融合
            B->>LLM: gte-rerank 重排 Top-N
            B->>LLM: 流式生成（answer_generation prompt）
            LLM-->>E: SSE delta stream（附引用来源）
        end
        B->>DB: 写 Message + 更新用户画像
    end
```

### 9.3 转人工 & 坐席接单

```mermaid
sequenceDiagram
    participant E as 员工端
    participant B as Backend
    participant A as 坐席端

    E->>B: POST /api/conversations/{id}/transfer
    B->>B: 创建 Ticket（status=pending）
    B->>B: Conversation.status = transferred
    B-->>A: SSE event: new_ticket
    A->>B: POST /api/tickets/{id}/accept
    B->>B: Ticket.status=processing，agent_id=当前坐席
    B-->>E: SSE event: ticket_status_changed {processing}
    A->>B: POST /api/tickets/{id}/messages
    B->>B: 写 Message（role=agent）
    B-->>E: SSE event: new_agent_message
```

### 9.4 知识库入库（4路）

```mermaid
flowchart TD
    A[上传 MD 文件] --> B[按标题层级切片]
    B --> C{切片 > 512 tokens?}
    C -- 是 --> D[再拆段落]
    C -- 否 --> E[保持原切片]
    D --> E
    E --> F1[① 向量化 → SQLite BLOB]
    E --> F2[② FTS5 关键词索引]
    E --> F3[③ 元数据写入]
    E --> F4[④ LLM 抽取 QA 对 → Q 向量化 → QA库]
    F1 & F2 & F3 & F4 --> G[Document.status = completed]
    G --> H[SSE 推送前端进度]
```

---

## 十、原型说明

| 文件 | 路径 |
|------|------|
| 智能客服原型.pen | `.output/prototypes/智能客服原型.pen` |

**界面对应关系：**

| Frame | 对应页面 | 对应模块 |
|-------|---------|---------|
| S1 登录页 | P1 /login | M1 |
| S2 员工端 | P2 /employee | M2 M3 M4 |
| S3 坐席端 | P3 /agent | M5 |
| S4 知识库 | P4 /admin/knowledge | M6 |
| S5 用户管理 | P5 /admin/users | M7 |
| S6 数据统计 | P6 /admin/statistics | M8 |

---

## 十一、技术风险与缓解

| 风险 | 等级 | 缓解措施 |
|------|------|---------|
| SQLite 并发写入（知识库4路入库） | 中 | 入库用 asyncio 串行写，召回只读无锁；内部系统 QPS 低可接受 |
| 百炼 Embedding API 限流 | 低 | 批量切片加 sleep(0.1)，单次 batch ≤ 25 条 |
| SQLite BLOB 余弦相似度性能 | 中 | MVP 文档量 < 100 篇，Python 侧计算可接受；V2 可迁移 chromadb |
| SSE 长连接断线重连 | 低 | 前端 EventSource 自动重连，后端记录最后事件 ID |
| LLM 意图识别准确率 | 中 | 关键词规则优先兜底，LLM 仅处理规则未命中 case |
| JWT Token 安全 | 低 | token 存 localStorage，后端验证签名；V2 可迁移 httpOnly cookie |
