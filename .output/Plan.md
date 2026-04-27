# 开发计划

> 设计阶段与开发阶段的衔接文件。所有开发进度以本文件为准。
> 版本：V1 / MVP — 2026-04-11

---

## 一、功能清单总览

| 序号 | 功能名称 | 一句话描述 | 对应页面 | 优先级 | 状态 |
|------|---------|-----------|---------|--------|------|
| F01 | 用户登录 | 用账号密码登录，按角色跳转对应页面 | P1 登录页 | MVP | 待开发 |
| F02 | 上传知识库 | 管理员上传 MD 文件，触发4路入库 | P2 知识库 | MVP | 待开发 |
| F03 | 查看入库进度 | 实时显示文档入库状态和进度 | P2 知识库 | MVP | 待开发 |
| F04 | 用户注册 | 管理员或初始化脚本创建账号 | P1 注册页 | MVP | 待开发 |
| F05 | 新建对话 | 员工发起一次新的 AI 对话 | P3 员工端 | MVP | 待开发 |
| F06 | AI 智能问答 | 员工发消息，AI 通过 RAG 流式回答 | P3 员工端 | MVP | 待开发 |
| F07 | 对话历史列表 | 按时间倒序展示历史对话，可搜索 | P3 员工端 | MVP | 待开发 |
| F08 | 查看 & 继续对话 | 点击历史对话进入，进行中可继续发消息 | P3 员工端 | MVP | 待开发 |
| F09 | 搜索对话 | 按关键词搜索对话标题 | P3 员工端 | MVP | 待开发 |
| F10 | 删除对话 | 删除历史对话（处理中工单不可删） | P3 员工端 | MVP | 待开发 |
| F11 | 结束对话 | 员工主动结束，标记 AI 已解决（计入自助率） | P3 员工端 | MVP | 待开发 |
| F12 | 转人工 | 员工发起转人工，创建工单并通知坐席 | P3 员工端 | MVP | 待开发 |
| F13 | 工单列表 | 坐席查看三种状态工单列表（Tab 切换） | P4 坐席端 | MVP | 待开发 |
| F14 | 接单 | 坐席接下待处理工单，工单变为处理中 | P4 坐席端 | MVP | 待开发 |
| F15 | 坐席回复 | 坐席发消息，实时同步到员工端 | P4 坐席端 | MVP | 待开发 |
| F16 | AI 辅助回复 | 坐席一键获取 AI 建议，编辑后发送 | P4 坐席端 | MVP | 待开发 |
| F17 | 填单分类 | 坐席手动填写工单类别（4 类） | P4 坐席端 | MVP | 待开发 |
| F18 | 结束工单 | 坐席结束工单，对话变为只读 | P4 坐席端 | MVP | 待开发 |
| F19 | 用户列表 | 管理员按角色筛选查看用户 | P5 用户管理 | MVP | 待开发 |
| F20 | 创建用户 | 管理员创建新账号并指定角色 | P5 用户管理 | MVP | 待开发 |
| F21 | 启用/禁用用户 | 管理员切换用户账号状态 | P5 用户管理 | MVP | 待开发 |
| F22 | 数据统计看板 | 管理员查看自助率、工单量等指标和图表 | P6 数据统计 | MVP | 待开发 |

---

## 二、数据契约摘要

> 完整数据契约见 PRD.md 第六章；接口契约见 api-contracts.md

### 统一响应格式
- 成功：`{"code": 200, "message": "success", "data": { ... }}`
- 错误：`{"code": <错误码>, "message": "<错误描述>", "data": null}`
- 分页：`{"code": 200, "data": {"items": [...], "total": N, "page": N, "page_size": N}}`
- SSE：`data: {"type": "delta"|"ticket_event"|"message_event", ...}`

### 核心实体字段

| 实体 | 关键字段 |
|------|---------|
| User | id, username, role(employee/agent/admin), is_active, department, position, frequent_topics |
| Conversation | id, user_id, title, status(active/transferred/closed) |
| Message | id, conversation_id, role(user/assistant/agent), content, sources, created_at |
| Ticket | id, conversation_id, employee_id, agent_id, status(pending/processing/closed), category(故障类/流程类/权限类/咨询类), intent_level1, intent_level2 |
| Document | id, filename, status(processing/completed/failed), chunk_count, qa_pair_count |
| Chunk | id, document_id, content, heading_path, embedding(BLOB), token_count |
| QAPair | id, document_id, question, answer, q_embedding(BLOB) |

---

## 三、前端开发清单

| 序号 | 页面名称 | 涉及功能 | Mock 数据来源 | 状态 |
|------|---------|---------|--------------|------|
| P01 | 登录 / 注册页 | F01 F02 | api-contracts.md `POST /api/auth/login` `POST /api/auth/register` | 待开发 |
| P02 | 知识库页 | F02 F03 | api-contracts.md `POST /api/knowledge/documents` `GET /api/knowledge/documents` | ✅ 已完成 |
| P03 | 员工端 | F05 F06 F07 F08 F09 F10 F11 F12 | api-contracts.md `GET/POST /api/conversations` `GET /api/sse/connect` | ✅ 已完成 |
| P04 | 坐席端 | F13 F14 F15 F16 F17 F18 | api-contracts.md `GET /api/tickets` `POST /api/tickets/{id}/accept` 等 | ✅ 已完成 |
| P05 | 用户管理页 | F19 F20 F21 | api-contracts.md `GET/POST /api/users` `PATCH /api/users/{id}/status` | ✅ 已完成 |
| P06 | 数据统计页 | F22 | api-contracts.md `GET /api/statistics` | ✅ 已完成 |

> Mock 数据集中存放在 `frontend/src/mocks/`，格式严格遵守 api-contracts.md。

### 前端验收标准
- [x] 所有页面 UI 与原型（`prototypes/智能客服原型.pen`）一致
- [x] 所有页面使用 Mock 数据可正常交互
- [x] Mock 数据格式与 api-contracts.md 完全一致
- [x] 路由守卫生效（未登录重定向 /login，角色不符重定向对应首页）
- [x] SSE 订阅逻辑在前端模拟正常工作
- [x] **用户验收通过** ✅ 2026-04-11

> 前端验收通过后，才能进入后端开发。

---

## 四、后端开发清单

### Python 环境
- **Python 指令**：`python`（conda py311 环境下）
- **虚拟环境**：conda env `py311`（`conda activate py311`）
- **启动命令**：`cd backend && PYTHONPATH=.. python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000`
- [x] 用户已确认 Python 指令（Python 3.11.15）
- [x] 用户已确认 .env 配置（SECRET_KEY 已生成，DASHSCOPE_API_KEY 待用户手动填入）

| 序号 | 功能名称 | 依赖 | 对应接口 | 状态 |
|------|---------|------|---------|------|
| B00 | 基础设施 | 无 | `GET /health` | ✅ 已完成 2026-04-11 |
| B01 | 用户注册 & 登录 | B00 | `POST /api/auth/register` `POST /api/auth/login` `GET /api/auth/me` | ✅ 已完成 2026-04-11 |
| B02 | JWT 中间件 & 角色鉴权 | B01 | 全局依赖注入 | ✅ 已完成 2026-04-11 |
| B03 | 知识库文档管理 | B02 | `GET /api/knowledge/documents` `DELETE /api/knowledge/documents/{id}` | ✅ 已完成 2026-04-11 |
| B04 | SSE 长连接服务 | B02 | `GET /api/sse/connect` | ✅ 已完成 2026-04-11 |
| B05 | 知识库4路入库 | B03 B04 | `POST /api/knowledge/documents` `GET /api/knowledge/documents/{id}/status` | ✅ 已完成 2026-04-11 |
| B06 | 对话 CRUD | B02 | `GET/POST /api/conversations` `DELETE /api/conversations/{id}` | 待开发 |
| B07 | 消息发送 & RAG 链路 | B06 B04 B05 | `POST /api/conversations/{id}/messages` | 待开发 |
| B08 | 结束对话 & 转人工 | B06 B04 | `POST /api/conversations/{id}/close` `POST /api/conversations/{id}/transfer` | 待开发 |
| B09 | 工单列表 & 详情 | B06 | `GET /api/tickets` `GET /api/tickets/{id}` | 待开发 |
| B10 | 接单 & 结束工单 | B09 B04 | `POST /api/tickets/{id}/accept` `POST /api/tickets/{id}/close` | 待开发 |
| B11 | 坐席回复 | B09 B04 | `POST /api/tickets/{id}/messages` | 待开发 |
| B12 | 填单分类 | B09 | `PATCH /api/tickets/{id}/category` | 待开发 |
| B13 | 坐席 AI 辅助 | B09 B07（复用 RAG） | `POST /api/tickets/{id}/ai-assist` | 待开发 |
| B14 | 用户管理 | B02 | `GET /api/users` `POST /api/users` `PATCH /api/users/{id}/status` | 待开发 |
| B15 | 数据统计 | B02 | `GET /api/statistics` | 待开发 |

> 每个功能开发前须触发 `feature-planning` skill 生成分层实现思路（写在本文件对应功能下方）。
> 每个功能完成后须提供测试指令（前端测试 + 终端测试）。

---

## 五、功能详情（开发时逐个展开）

> 以下内容在开发每个功能时由 feature-planning skill 写入。

### B00：基础设施（依赖：无）

> 分层实现思路由 feature-plan skill 生成，用户确认后动工。

#### 功能目标
- 搭好后端骨架：配置加载、数据库连接、统一响应格式、错误处理、应用入口，让后续所有功能开发都有标准可依。启动后访问 `/health` 能拿到 JSON 响应即算成功。

#### 关键决策说明
- **响应格式适配**：PyCore 内置的 `success_response` 返回 `{"success": true, "data": ...}` 格式，但 api-contracts.md 定义的是 `{"code": 200, "message": "success", "data": ...}` 格式。需要在 `src/core/responses.py` 中创建一套薄封装，让路由层用统一函数就能输出合同格式，前端 Mock 切真实后端时零改动。
- **配置加载**：使用 `pydantic-settings` 的 `BaseSettings` 直接从 `.env` 加载，而非 PyCore 的 TOML ConfigManager（本项目无 TOML 配置文件）。

#### 预计涉及文件
- 新建：`backend/src/core/config.py` — 全局配置（从 .env 加载）
- 新建：`backend/src/core/responses.py` — 统一响应函数（匹配 api-contracts.md 格式）
- 新建：`backend/src/db/session.py` — 异步数据库引擎 & 会话工厂
- 新建：`backend/src/db/models.py` — ORM Base 声明
- 新建：`backend/src/main.py` — 应用入口

#### 分层实现思路
- [ ] **步骤 1：配置模块 `core/config.py`**
  - 目标：用 pydantic-settings 定义 AppSettings，自动从 `.env` 读取所有配置项（DATABASE_URL、SECRET_KEY、百炼模型名等）。
  - 产出：全局 `settings` 实例，后续所有模块 import 即用。

- [ ] **步骤 2：统一响应 `core/responses.py`**
  - 目标：封装 `ok()` / `fail()` / `paginated()` 三个函数，输出 `{"code": N, "message": "...", "data": ...}` 格式，与 api-contracts.md 对齐。
  - 产出：路由层调用这些函数返回 JSONResponse，前端无需修改。
  - 说明：同时注册全局异常处理器，把 HTTPException 和未捕获异常也包成统一格式。

- [ ] **步骤 3：数据库会话 `db/session.py` + `db/models.py`**
  - 目标：创建异步 SQLAlchemy 引擎和会话工厂，声明 ORM Base，提供 `init_db` / `close_db` 生命周期函数。
  - 产出：`get_db` 依赖注入函数，后续 Repository 层可直接使用。
  - 说明：`init_db` 中执行 `create_all`，开发阶段免迁移工具。

- [ ] **步骤 4：应用入口 `main.py`**
  - 目标：用 PyCore 的 `APIServer` + `APIConfig` 组装应用，注册生命周期、CORS、全局异常处理器。
  - 产出：`app` 对象，uvicorn 可直接启动。`/health` 由 APIServer 自动提供。

#### 用户测试思路
- 测试入口：终端启动后端服务
- 触发方式：浏览器或 curl 访问 `http://localhost:8000/health`
- 成功表现：返回 `{"status": "healthy", "version": "1.0.0"}`；访问 `http://localhost:8000/docs` 看到 Swagger 文档
- 排查重点：终端日志、.env 是否被正确读取

- [ ] **用户测试通过（本人执行后勾选）**

### B01：用户注册 & 登录（依赖：B00）

> 分层实现思路由 feature-plan skill 生成，用户确认后动工。

#### 功能目标
- 实现注册、登录、获取当前用户信息三个接口。注册时用 bcrypt 哈希密码，登录时签发 JWT Token，前端拿到 Token 后所有后续请求都带上它。

#### 预计涉及文件
- 新建：`backend/src/models/user.py` — Pydantic 请求/响应模型
- 新建：`backend/src/core/security.py` — 密码哈希 + JWT 签发/验证
- 修改：`backend/src/db/models.py` — 增加 User ORM 表
- 新建：`backend/src/repositories/user.py` — 用户数据访问
- 新建：`backend/src/services/user.py` — 注册/登录业务逻辑
- 新建：`backend/src/api/deps.py` — `get_current_user` 依赖注入
- 新建：`backend/src/api/routes/auth.py` — 三个认证路由
- 修改：`backend/src/main.py` — 注册 auth_router

#### 分层实现思路
- [x] **层 1：Pydantic 模型 `models/user.py`**
  - 目标：定义 `UserCreate`（注册入参）、`UserLogin`（登录入参）、`UserPublic`（脱敏出参）、`LoginResponseData`（Token+用户），与 api-contracts.md M1 字段一一对应。

- [x] **层 2：安全工具 `core/security.py`**
  - 目标：封装 `hash_password` / `verify_password`（bcrypt）和 `create_access_token` / `decode_access_token`（python-jose）。

- [x] **层 3：ORM 表 `db/models.py` 增加 User**
  - 目标：建 users 表，包含 id、username（唯一索引）、hashed_password、role、is_active、department、position、frequent_topics、created_at。

- [x] **层 4：Repository `repositories/user.py`**
  - 目标：封装 get_by_id、get_by_username、create 三个基础数据操作。

- [x] **层 5：Service `services/user.py`**
  - 目标：register（查重→哈希→入库）、login（查用户→验密码→验状态→签 Token）。

- [x] **层 6：依赖注入 `api/deps.py` + 路由 `api/routes/auth.py`**
  - 目标：`get_current_user` 从 Authorization Header 解析 Token、查库返回 User。auth_router 暴露 register / login / me 三个端点，返回统一格式。

- [x] **层 7：前端联调**
  - 目标：`frontend/.env` 已设 `VITE_USE_MOCK=false`，`authService` 走真实 `/api/auth/*`（baseURL 已含 `/api`）。

#### 用户测试思路
- 测试入口：终端 curl + 前端登录页
- 触发方式：curl 注册 → curl 登录 → 带 Token curl /me；或打开前端登录页操作
- 成功表现：注册返回用户信息；登录返回 Token；/me 带 Token 返回当前用户
- 排查重点：终端日志、接口返回 JSON、.env 中 SECRET_KEY 是否为空

#### B01 测试命令（验收用）
```bash
# 注册（首次账号）
curl -s -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"admin1","password":"Abc123!@#","role":"admin"}'

# 登录
curl -s -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin1","password":"Abc123!@#"}'

# /me（将上一步返回的 access_token 填入）
curl -s http://localhost:8000/api/auth/me \
  -H "Authorization: Bearer <access_token>"
```

- [x] **用户测试通过（本人执行后勾选）**

### B02：JWT 中间件 & 角色鉴权（依赖：B01）

> 分层实现思路：FastAPI 以 `Depends` 为主链路；JWT 校验已在 `get_current_user` 完成，本步补齐**按角色放行**与**可选登录**。

#### 功能目标
- 提供可复用的 `require_roles(*roles)`，后续知识库、工单、统计等路由一行声明即可限制 `employee` / `agent` / `admin`。
- 提供 `get_current_user_optional`，供未来「未登录也可访问、登录后增强」类接口使用。
- 提供轻量探针路由 `/api/preflight/*` 便于 curl 验收 403/200。

#### 涉及文件
- 新建：`backend/src/core/constants.py` — 角色常量
- 修改：`backend/src/api/deps.py` — `require_roles`、`get_current_user_optional`、`CurrentUser` 别名
- 新建：`backend/src/api/routes/preflight.py` — 探针路由（验收用）
- 修改：`backend/src/main.py` — 注册 `preflight_router`

#### 分层说明
- 本功能无新增 ORM/Service；业务规则为「当前用户 role ∈ 允许集合」。
- 与前端路由 `meta.role`（employee / agent / admin）一致。

#### B02 测试命令
```bash
# 用 employee 账号登录拿到 TOKEN 后：
curl -s http://localhost:8000/api/preflight/employee -H "Authorization: Bearer $TOKEN"
# 预期 200，data 含 username

# 同一 TOKEN 访问 admin 探针：
curl -s http://localhost:8000/api/preflight/admin -H "Authorization: Bearer $TOKEN"
# 预期 403，message 含无权限
```

- [x] **用户测试通过（本人执行后勾选）** ✅ 2026-04-11

### B03：知识库文档管理（依赖：B02）

#### 功能目标
- 管理员分页查询已上传文档列表；按 id 删除文档元数据。关联切片/向量/QA 物理删除在 **B05** 与表结构一并补齐。

#### 涉及文件
- 修改：`backend/src/db/models.py` — `KnowledgeDocument` 表
- 新建：`backend/src/models/knowledge.py` — `KnowledgeDocumentPublic`（可选扩展）
- 新建：`backend/src/repositories/knowledge.py`
- 新建：`backend/src/services/knowledge.py`
- 新建：`backend/src/api/routes/knowledge.py`
- 修改：`backend/src/main.py` — 注册 `knowledge_router`

#### 接口
- `GET /api/knowledge/documents?page=&page_size=` — **admin**
- `DELETE /api/knowledge/documents/{document_id}` — **admin**

#### B03 测试命令
```bash
# 管理员 TOKEN
curl -s "http://localhost:8000/api/knowledge/documents?page=1&page_size=20" \
  -H "Authorization: Bearer $TOKEN"

# 删除（将 id 换为实际存在的文档 id）
curl -s -X DELETE "http://localhost:8000/api/knowledge/documents/1" \
  -H "Authorization: Bearer $TOKEN"
```

- [x] **用户测试通过（本人执行后勾选）** ✅ 2026-04-11

### B04：SSE 长连接服务（依赖：B02）

#### 功能目标
- `GET /api/sse/connect`：`text/event-stream`，已登录用户保持长连接；每 30s 发送 `{"type":"ping"}`；内存 Hub 支持后续业务向指定 `user_id` 推送 `ticket_event` / `message_event`。
- 鉴权：支持 `Authorization: Bearer`（curl）与 Query `token=`（浏览器 `EventSource` 无法自定义 Header）。

#### 涉及文件
- 新建：`backend/src/services/sse_hub.py` — 订阅/取消订阅、`publish_to_user`
- 修改：`backend/src/api/deps.py` — `get_sse_user`
- 新建：`backend/src/api/routes/sse.py`
- 修改：`backend/src/main.py`

#### B04 测试命令
```bash
# Header 方式（curl）
curl -N -s "http://localhost:8000/api/sse/connect" -H "Authorization: Bearer $TOKEN"

# Query 方式（模拟浏览器）
curl -N -s "http://localhost:8000/api/sse/connect?token=$TOKEN"
```

- [x] **用户测试通过（本人执行后勾选）** ✅ 2026-04-11

### B05：知识库4路入库（依赖：B03 B04）

#### 功能目标
- `POST /api/knowledge/documents`：multipart 上传 `.md`（≤10MB），落盘 `backend/data/uploads/{id}.md`，写库后 **BackgroundTasks** 触发四路并发入库。
- 四路：`vector`（百炼 embedding + `knowledge_chunks.embedding`）、`keyword`（FTS5 `knowledge_chunks_fts`）、`metadata`（chunk `meta_json`）、`qa`（百炼 LLM 抽 QA + `knowledge_qa_pairs` + 问题向量）。
- `GET /api/knowledge/documents/{id}/status`：返回 `progress` 四键状态与计数。
- 需配置 **`DASHSCOPE_API_KEY`**；未配置时文档标记失败。

#### B05 测试命令
```bash
curl -s -X POST http://localhost:8000/api/knowledge/documents \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@./某文件.md"

curl -s "http://localhost:8000/api/knowledge/documents/1/status" \
  -H "Authorization: Bearer $TOKEN"
```

- [x] **用户测试通过（本人执行后勾选）** ✅ 2026-04-11

### B06：对话 CRUD（依赖：B02）

> 分层实现思路由 feature-plan skill 生成，用户确认后动工。

#### 功能目标
- 员工可以新建对话、查看自己的对话列表（支持关键词搜索标题）、进入对话查看历史消息、删除对话（工单处理中不可删）。
- 本模块不涉及 AI 回复（B07）和转人工（B08），只做数据的增删查。

#### 预计涉及文件
- 修改：`backend/src/db/models.py` — 新增 `Conversation`、`Message` 两张表
- 新建：`backend/src/models/conversation.py` — Pydantic 请求/响应模型
- 新建：`backend/src/repositories/conversation.py` — 对话 & 消息的数据库操作
- 新建：`backend/src/services/conversation.py` — 业务规则（删除限制等）
- 新建：`backend/src/api/routes/conversation.py` — 路由
- 修改：`backend/src/main.py` — 注册新路由

#### 分层实现思路

- [ ] **层 1：ORM 表结构**
  - 目标：在数据库建好 `conversations` 和 `messages` 两张表，确立关联关系。
  - 产出：`Conversation`（id, user_id, title, status, created_at, updated_at）；`Message`（id, conversation_id, role, content, sources_json, created_at）；`Conversation` 与 `User` 为多对一，`Message` 与 `Conversation` 为多对一，均设 CASCADE 删除。

- [ ] **层 2：Pydantic 模型**
  - 目标：定义前后端对齐的请求/响应字段，严格匹配 api-contracts.md。
  - 产出：`ConversationPublic`（含 ticket_id/ticket_status 关联字段）、`ConversationDetail`（含 messages 列表）、`MessagePublic`（含 sources 数组）。

- [ ] **层 3：Repository**
  - 目标：把所有数据库读写收口到这一层，Service 不直接写 SQL。
  - 产出：按 user_id 分页查询 + 标题关键词过滤；按 id 查单条；新建对话；查对话下所有消息；删除对话（物理删除，级联删消息）。

- [ ] **层 4：Service**
  - 目标：承接业务规则——删除时先检查是否有处理中的工单，有则拒绝；新建对话时 title 默认为空字符串。
  - 产出：`list_conversations`、`create_conversation`、`get_conversation_with_messages`、`delete_conversation` 四个方法。

- [ ] **层 5：API 路由**
  - 目标：暴露 4 个接口，均要求 `employee` 角色；`GET /api/conversations` 支持 `q`/`page`/`page_size` 查询参数。
  - 产出：`GET /api/conversations`、`POST /api/conversations`、`GET /api/conversations/{id}/messages`、`DELETE /api/conversations/{id}`。

- [ ] **层 6：前端联调**
  - 目标：员工端从 Mock 切到真实后端，对话列表、新建对话、消息历史、删除对话均走真实接口。
  - 产出：修改 `conversationService.ts` 相关 Mock 调用，去除 `[Mock]` 标识，与后端联调通过。

#### 用户测试思路
- 测试入口：浏览器登录员工账号，进入员工端主页
- 触发方式：点击「新建对话」→ 对话出现在左侧列表；点击某条对话可进入查看；点击删除图标可删除
- 成功表现：列表正常显示（含 created_at、status）；消息页面能加载历史消息；删除后列表立即更新
- 排查重点：先看后端终端日志是否有报错，再看浏览器 Network 面板的接口返回值

- [ ] **用户测试通过（本人执行后勾选）**

### B07：消息发送 & RAG 链路
（同上）

### B08：结束对话 & 转人工
（同上）

### B09：工单列表 & 详情
（同上）

### B10：接单 & 结束工单
（同上）

### B11：坐席回复
（同上）

### B12：填单分类
（同上）

### B13：坐席 AI 辅助
（同上）

### B14：用户管理
（同上）

### B15：数据统计
（同上）
