// ── 通用响应结构 ──────────────────────────────────────────
export interface ApiResponse<T = unknown> {
  code: number
  message: string
  data: T
}

export interface PageData<T> {
  items: T[]
  total: number
  page: number
  page_size: number
}

// ── 用户 ──────────────────────────────────────────────────
export type UserRole = 'employee' | 'agent' | 'admin'

export interface User {
  id: number
  username: string
  role: UserRole
  is_active: boolean
  department?: string
  position?: string
  frequent_topics?: string[]
  created_at?: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
  user: User
}

// ── 对话 ──────────────────────────────────────────────────
export type ConversationStatus = 'active' | 'transferred' | 'closed'
export type TicketStatus = 'pending' | 'processing' | 'closed'

export interface Conversation {
  id: number
  title: string
  status: ConversationStatus
  created_at: string
  updated_at: string
  ticket_id: number | null
  ticket_status: TicketStatus | null
}

export type MessageRole = 'user' | 'assistant' | 'agent'

export interface MessageSource {
  chunk_id: number
  heading_path: string
  content: string
}

export interface Message {
  id: number
  conversation_id?: number
  role: MessageRole
  content: string
  sources: MessageSource[] | null
  created_at: string
}

export interface ConversationDetail {
  conversation: Conversation & { ticket_id: number | null; ticket_status: TicketStatus | null }
  messages: Message[]
}

// ── 工单 ──────────────────────────────────────────────────
export type TicketCategory = '故障类' | '流程类' | '权限类' | '咨询类'

export interface Ticket {
  id: number
  conversation_id: number
  employee_id: number
  employee_name: string
  agent_id: number | null
  agent_name?: string | null
  status: TicketStatus
  category: TicketCategory | null
  intent_level1: string | null
  intent_level2: string | null
  created_at: string
  closed_at: string | null
}

export interface TicketDetail {
  ticket: Ticket
  messages: Message[]
}

// ── 知识库 ─────────────────────────────────────────────────
export type DocumentStatus = 'processing' | 'completed' | 'failed'

export interface KnowledgeDocument {
  id: number
  filename: string
  status: DocumentStatus
  chunk_count: number
  qa_pair_count: number
  uploaded_at: string
}

// ── 数据统计 ───────────────────────────────────────────────
export interface StatsMetrics {
  total_conversations: number
  total_tickets: number
  self_service_rate: number
  transfer_rate: number
  avg_ticket_resolve_minutes: number
}

export interface DailyTrend {
  date: string
  conversations: number
  tickets: number
}

export interface CategoryDistribution {
  category: string
  count: number
}

export interface Statistics {
  period: { start: string; end: string }
  metrics: StatsMetrics
  daily_trend: DailyTrend[]
  category_distribution: CategoryDistribution[]
}

// ── SSE ───────────────────────────────────────────────────
export interface SseDelta {
  type: 'delta'
  delta: string
  done: boolean
  sources?: MessageSource[]
}

export interface SseTicketEvent {
  type: 'ticket_event'
  event: 'new_ticket' | 'ticket_status_changed'
  ticket_id: number
  conversation_id?: number
  employee_name?: string
  status?: TicketStatus
}

export interface SseMessageEvent {
  type: 'message_event'
  event: 'new_agent_message'
  ticket_id: number
  message: Message
}
