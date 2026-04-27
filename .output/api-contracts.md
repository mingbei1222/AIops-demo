# 接口契约

> 前端 Mock 和后端实现的唯一对齐依据。任何变更必须同步更新本文件。
> 版本：V1 / MVP — 2026-04-11

---

## 通用约定

### 统一响应格式

```json
// 成功
{"code": 200, "message": "success", "data": { ... }}

// 错误
{"code": 400, "message": "参数错误", "data": null}

// 分页
{"code": 200, "message": "success", "data": {"items": [...], "total": 100, "page": 1, "page_size": 20}}
```

### HTTP 状态码

| 状态码 | 含义 |
|--------|------|
| 200 | 成功 |
| 400 | 参数错误 |
| 401 | 未认证 / Token 无效 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

### 认证方式

所有需要认证的接口在 Header 中携带：
```
Authorization: Bearer <access_token>
```

### SSE 格式

```
data: {"type": "delta", "delta": "文字片段", "done": false}
data: {"type": "delta", "delta": "", "done": true, "sources": [{"chunk_id": 1, "heading_path": "标题/子标题", "content": "片段内容"}]}
data: {"type": "ticket_event", "event": "new_ticket", "ticket_id": 1}
data: {"type": "ticket_event", "event": "ticket_status_changed", "ticket_id": 1, "status": "processing"}
data: {"type": "message_event", "event": "new_agent_message", "ticket_id": 1, "message": { ...Message对象... }}
```

---

## 一、认证模块（M1）

### POST /api/auth/register

**说明：** 注册新用户（管理员创建账号也走此接口，由管理员指定角色）

**请求体：**
```json
{
  "username": "zhangsan",
  "password": "Abc123!@#",
  "role": "employee"
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| username | string | ✓ | 3-50字符，唯一 |
| password | string | ✓ | 8-100字符 |
| role | string | ✓ | `employee` / `agent` / `admin` |

**响应（成功 200）：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1,
    "username": "zhangsan",
    "role": "employee",
    "is_active": true,
    "created_at": "2026-04-11T10:00:00Z"
  }
}
```

**响应（失败 400）：**
```json
{"code": 400, "message": "用户名已存在", "data": null}
```

---

### POST /api/auth/login

**说明：** 用户登录，返回 JWT Token

**请求体：**
```json
{
  "username": "zhangsan",
  "password": "Abc123!@#"
}
```

**响应（成功 200）：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "user": {
      "id": 1,
      "username": "zhangsan",
      "role": "employee",
      "is_active": true
    }
  }
}
```

**响应（失败 401）：**
```json
{"code": 401, "message": "用户名或密码错误", "data": null}
```

**响应（失败 403）：**
```json
{"code": 403, "message": "账号已被禁用", "data": null}
```

---

### GET /api/auth/me

**说明：** 获取当前登录用户信息（用于前端初始化）

**响应（成功 200）：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1,
    "username": "zhangsan",
    "role": "employee",
    "is_active": true,
    "department": "IT部门",
    "position": "工程师",
    "frequent_topics": ["软件使用", "网络接入"]
  }
}
```

---

## 二、对话模块（M2 M3 M4）— 员工端

### GET /api/conversations

**说明：** 获取当前员工的对话列表（时间倒序）

**Query 参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| page | int | 否 | 默认 1 |
| page_size | int | 否 | 默认 20 |
| q | string | 否 | 搜索关键词（匹配对话标题） |

**响应（成功 200）：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "items": [
      {
        "id": 1,
        "title": "VPN 连接不上怎么办",
        "status": "active",
        "created_at": "2026-04-11T09:00:00Z",
        "updated_at": "2026-04-11T09:30:00Z",
        "ticket_id": null,
        "ticket_status": null
      },
      {
        "id": 2,
        "title": "申请 PS 软件授权",
        "status": "transferred",
        "created_at": "2026-04-10T14:00:00Z",
        "updated_at": "2026-04-10T15:00:00Z",
        "ticket_id": 3,
        "ticket_status": "processing"
      }
    ],
    "total": 12,
    "page": 1,
    "page_size": 20
  }
}
```

---

### POST /api/conversations

**说明：** 新建对话

**请求体：** 无需请求体，后端自动关联当前用户

**响应（成功 200）：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 5,
    "title": "",
    "status": "active",
    "created_at": "2026-04-11T10:00:00Z",
    "updated_at": "2026-04-11T10:00:00Z",
    "ticket_id": null,
    "ticket_status": null
  }
}
```

---

### DELETE /api/conversations/{conversation_id}

**说明：** 删除对话

**路径参数：** `conversation_id`（int）

**规则：** 已转人工且工单仍在 `processing` 状态的对话不可删除

**响应（成功 200）：**
```json
{"code": 200, "message": "success", "data": null}
```

**响应（失败 400）：**
```json
{"code": 400, "message": "工单处理中，无法删除对话", "data": null}
```

---

### GET /api/conversations/{conversation_id}/messages

**说明：** 获取对话中的所有消息

**路径参数：** `conversation_id`（int）

**响应（成功 200）：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "conversation": {
      "id": 1,
      "title": "VPN 连接不上怎么办",
      "status": "active",
      "ticket_id": null,
      "ticket_status": null
    },
    "messages": [
      {
        "id": 1,
        "role": "user",
        "content": "VPN 连接不上怎么办？",
        "sources": null,
        "created_at": "2026-04-11T09:00:00Z"
      },
      {
        "id": 2,
        "role": "assistant",
        "content": "请按以下步骤排查：1. 检查网络连通性...",
        "sources": [
          {"chunk_id": 12, "heading_path": "网络/VPN配置", "content": "VPN 连接失败时，首先检查..."}
        ],
        "created_at": "2026-04-11T09:00:05Z"
      }
    ]
  }
}
```

---

### POST /api/conversations/{conversation_id}/messages

**说明：** 发送消息，触发 AI 回答（SSE 流式响应）

**路径参数：** `conversation_id`（int）

**请求体：**
```json
{
  "content": "VPN 连接不上怎么办？"
}
```

**响应：** SSE 流（`Content-Type: text/event-stream`）

```
data: {"type": "delta", "delta": "请按以下步骤排查：", "done": false}
data: {"type": "delta", "delta": "1. 检查网络...", "done": false}
data: {"type": "delta", "delta": "", "done": true, "sources": [{"chunk_id": 12, "heading_path": "网络/VPN配置", "content": "VPN 连接失败时..."}]}
```

**规则：**
- 对话 `status = closed` 时返回 400
- 对话 `status = transferred` 时返回 400

**响应（失败 400）：**
```json
{"code": 400, "message": "对话已结束，无法发送消息", "data": null}
```

---

### POST /api/conversations/{conversation_id}/close

**说明：** 员工点击「结束对话」，将对话标记为 AI 已解决

**路径参数：** `conversation_id`（int）

**规则：** 对话必须处于 `active` 状态

**响应（成功 200）：**
```json
{"code": 200, "message": "success", "data": {"status": "closed"}}
```

---

### POST /api/conversations/{conversation_id}/transfer

**说明：** 员工点击「转人工」，创建工单

**路径参数：** `conversation_id`（int）

**规则：** 对话必须处于 `active` 状态

**响应（成功 200）：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "ticket_id": 5,
    "ticket_status": "pending",
    "conversation_status": "transferred"
  }
}
```

**响应（失败 400）：**
```json
{"code": 400, "message": "对话已转人工或已结束", "data": null}
```

---

## 三、SSE 长连接

### GET /api/sse/connect

**说明：** 建立 SSE 长连接（员工端 & 坐席端均使用此接口）

**响应：** SSE 流（`Content-Type: text/event-stream`）

**事件类型：**

```
// 坐席端收到：新工单
data: {"type": "ticket_event", "event": "new_ticket", "ticket_id": 5, "conversation_id": 3, "employee_name": "张三"}

// 员工端收到：工单状态变更
data: {"type": "ticket_event", "event": "ticket_status_changed", "ticket_id": 5, "status": "processing"}

// 员工端收到：坐席新消息
data: {"type": "message_event", "event": "new_agent_message", "ticket_id": 5, "message": {"id": 10, "role": "agent", "content": "已收到您的工单，正在处理...", "created_at": "2026-04-11T10:05:00Z"}}

// 心跳（每 30s）
data: {"type": "ping"}
```

---

## 四、工单模块（M5）— 坐席端

### GET /api/tickets

**说明：** 获取工单列表

**Query 参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| status | string | 否 | `pending` / `processing` / `closed`，不传返回全部 |
| page | int | 否 | 默认 1 |
| page_size | int | 否 | 默认 20 |

**响应（成功 200）：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "items": [
      {
        "id": 5,
        "conversation_id": 3,
        "employee_id": 2,
        "employee_name": "张三",
        "agent_id": null,
        "status": "pending",
        "category": null,
        "intent_level1": "IT问题",
        "intent_level2": "软件故障",
        "created_at": "2026-04-11T10:00:00Z",
        "closed_at": null
      }
    ],
    "total": 8,
    "page": 1,
    "page_size": 20
  }
}
```

---

### GET /api/tickets/{ticket_id}

**说明：** 获取工单详情（含对话消息列表）

**路径参数：** `ticket_id`（int）

**响应（成功 200）：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "ticket": {
      "id": 5,
      "conversation_id": 3,
      "employee_id": 2,
      "employee_name": "张三",
      "agent_id": 4,
      "agent_name": "李四（坐席）",
      "status": "processing",
      "category": "故障类",
      "intent_level1": "IT问题",
      "intent_level2": "软件故障",
      "created_at": "2026-04-11T10:00:00Z",
      "closed_at": null
    },
    "messages": [
      {
        "id": 1,
        "role": "user",
        "content": "Photoshop 一直崩溃怎么办？",
        "sources": null,
        "created_at": "2026-04-11T09:50:00Z"
      },
      {
        "id": 2,
        "role": "assistant",
        "content": "建议先卸载重装...",
        "sources": [{"chunk_id": 5, "heading_path": "软件/Adobe", "content": "..."}],
        "created_at": "2026-04-11T09:50:10Z"
      },
      {
        "id": 10,
        "role": "agent",
        "content": "已帮您提交重装申请，预计明天完成。",
        "sources": null,
        "created_at": "2026-04-11T10:05:00Z"
      }
    ]
  }
}
```

---

### POST /api/tickets/{ticket_id}/accept

**说明：** 坐席接单

**路径参数：** `ticket_id`（int）

**规则：** 工单必须处于 `pending` 状态

**响应（成功 200）：**
```json
{
  "code": 200,
  "message": "success",
  "data": {"ticket_id": 5, "status": "processing", "agent_id": 4}
}
```

---

### POST /api/tickets/{ticket_id}/close

**说明：** 坐席结束工单

**路径参数：** `ticket_id`（int）

**规则：** 工单必须处于 `processing` 状态，且由当前坐席持有

**响应（成功 200）：**
```json
{
  "code": 200,
  "message": "success",
  "data": {"ticket_id": 5, "status": "closed", "closed_at": "2026-04-11T11:00:00Z"}
}
```

---

### POST /api/tickets/{ticket_id}/messages

**说明：** 坐席发送回复消息（实时同步到员工端 SSE）

**路径参数：** `ticket_id`（int）

**请求体：**
```json
{
  "content": "已帮您提交重装申请，预计明天完成。"
}
```

**规则：** 工单必须处于 `processing` 状态，且由当前坐席持有

**响应（成功 200）：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 10,
    "conversation_id": 3,
    "role": "agent",
    "content": "已帮您提交重装申请，预计明天完成。",
    "sources": null,
    "created_at": "2026-04-11T10:05:00Z"
  }
}
```

---

### PATCH /api/tickets/{ticket_id}/category

**说明：** 坐席填写工单分类

**路径参数：** `ticket_id`（int）

**请求体：**
```json
{
  "category": "故障类"
}
```

| category 枚举值 |
|----------------|
| `故障类` |
| `流程类` |
| `权限类` |
| `咨询类` |

**响应（成功 200）：**
```json
{"code": 200, "message": "success", "data": {"ticket_id": 5, "category": "故障类"}}
```

---

### POST /api/tickets/{ticket_id}/ai-assist

**说明：** 坐席获取 AI 辅助回复建议（RAG 链路，SSE 流式）

**路径参数：** `ticket_id`（int）

**响应：** SSE 流

```
data: {"type": "delta", "delta": "建议您先排查以下几点：", "done": false}
data: {"type": "delta", "delta": "1. 检查驱动版本...", "done": false}
data: {"type": "delta", "delta": "", "done": true, "sources": [{"chunk_id": 8, "heading_path": "硬件/驱动", "content": "..."}]}
```

---

## 五、知识库模块（M6）— 管理端

### GET /api/knowledge/documents

**说明：** 获取已上传的文档列表

**Query 参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| page | int | 否 | 默认 1 |
| page_size | int | 否 | 默认 20 |

**响应（成功 200）：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "items": [
      {
        "id": 1,
        "filename": "IT操作手册.md",
        "status": "completed",
        "chunk_count": 42,
        "qa_pair_count": 18,
        "uploaded_at": "2026-04-10T09:00:00Z"
      },
      {
        "id": 2,
        "filename": "权限申请流程.md",
        "status": "processing",
        "chunk_count": 0,
        "qa_pair_count": 0,
        "uploaded_at": "2026-04-11T10:00:00Z"
      }
    ],
    "total": 2,
    "page": 1,
    "page_size": 20
  }
}
```

---

### POST /api/knowledge/documents

**说明：** 上传 MD 文档（multipart/form-data），触发4路入库流程

**请求体：** `multipart/form-data`

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| file | file | ✓ | .md 文件，最大 10MB |

**响应（成功 200）：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 3,
    "filename": "网络配置指南.md",
    "status": "processing",
    "uploaded_at": "2026-04-11T10:30:00Z"
  }
}
```

**响应（失败 400）：**
```json
{"code": 400, "message": "仅支持 .md 格式文件", "data": null}
```

---

### DELETE /api/knowledge/documents/{document_id}

**说明：** 删除文档及其所有关联切片、QA对

**路径参数：** `document_id`（int）

**响应（成功 200）：**
```json
{"code": 200, "message": "success", "data": null}
```

---

### GET /api/knowledge/documents/{document_id}/status

**说明：** 查询文档入库进度（前端轮询或 SSE 推送）

**路径参数：** `document_id`（int）

**响应（成功 200）：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 2,
    "filename": "权限申请流程.md",
    "status": "processing",
    "progress": {
      "vector": "completed",
      "keyword": "completed",
      "metadata": "completed",
      "qa": "processing"
    },
    "chunk_count": 15,
    "qa_pair_count": 0
  }
}
```

---

## 六、用户管理模块（M7）— 管理端

### GET /api/users

**说明：** 获取用户列表

**Query 参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| role | string | 否 | `employee` / `agent` / `admin` |
| page | int | 否 | 默认 1 |
| page_size | int | 否 | 默认 20 |

**响应（成功 200）：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "items": [
      {
        "id": 1,
        "username": "zhangsan",
        "role": "employee",
        "is_active": true,
        "department": "IT部门",
        "created_at": "2026-04-01T08:00:00Z"
      },
      {
        "id": 2,
        "username": "lisi_agent",
        "role": "agent",
        "is_active": true,
        "department": null,
        "created_at": "2026-04-01T08:10:00Z"
      }
    ],
    "total": 15,
    "page": 1,
    "page_size": 20
  }
}
```

---

### POST /api/users

**说明：** 管理员创建用户（复用 `/api/auth/register` 逻辑，需 admin 权限）

**请求体：**
```json
{
  "username": "wangwu",
  "password": "Xyz789!@#",
  "role": "agent"
}
```

**响应（成功 200）：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 16,
    "username": "wangwu",
    "role": "agent",
    "is_active": true,
    "created_at": "2026-04-11T10:00:00Z"
  }
}
```

---

### PATCH /api/users/{user_id}/status

**说明：** 启用/禁用用户

**路径参数：** `user_id`（int）

**请求体：**
```json
{"is_active": false}
```

**规则：** 不可禁用自己（当前登录管理员）

**响应（成功 200）：**
```json
{"code": 200, "message": "success", "data": {"user_id": 3, "is_active": false}}
```

**响应（失败 400）：**
```json
{"code": 400, "message": "不可禁用当前账号", "data": null}
```

---

## 七、数据统计模块（M8）— 管理端

### GET /api/statistics

**说明：** 获取统计数据

**Query 参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| start_date | string | 否 | ISO8601 日期，默认 30 天前 |
| end_date | string | 否 | ISO8601 日期，默认今天 |

**响应（成功 200）：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "period": {"start": "2026-03-12", "end": "2026-04-11"},
    "metrics": {
      "total_conversations": 128,
      "total_tickets": 38,
      "self_service_rate": 0.703,
      "transfer_rate": 0.297,
      "avg_ticket_resolve_minutes": 42.5
    },
    "daily_trend": [
      {"date": "2026-04-10", "conversations": 12, "tickets": 4},
      {"date": "2026-04-11", "conversations": 9, "tickets": 2}
    ],
    "category_distribution": [
      {"category": "故障类", "count": 18},
      {"category": "权限类", "count": 11},
      {"category": "流程类", "count": 6},
      {"category": "咨询类", "count": 3}
    ]
  }
}
```

**指标计算规则：**
- `self_service_rate` = 状态为 `closed` 且无对应工单的对话数 / 总对话数（含 transferred）
- `transfer_rate` = 1 - self_service_rate
- `avg_ticket_resolve_minutes` = 所有 closed 工单的 (closed_at - created_at) 均值（分钟）

---

## 八、健康检查

### GET /health

**说明：** 服务健康检查（无需认证）

**响应（成功 200）：**
```json
{"status": "ok", "version": "1.0.0"}
```
