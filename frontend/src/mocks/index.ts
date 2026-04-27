// ── Auth ──────────────────────────────────────────────────
import type {
  LoginResponse, User, UserRole, Conversation, ConversationDetail, Message,
  Ticket, TicketDetail, TicketCategory, KnowledgeDocument, Statistics, PageData,
} from '@/types'

let _nextId = 100

const mockUsers: User[] = [
  { id: 1, username: '[Mock] 张三', role: 'employee', is_active: true, department: 'IT部门', position: '工程师', frequent_topics: ['软件使用', '网络接入'] },
  { id: 2, username: '[Mock] 李四（坐席）', role: 'agent', is_active: true },
  { id: 3, username: '[Mock] 管理员', role: 'admin', is_active: true },
  { id: 4, username: '[Mock] 王五', role: 'employee', is_active: true, department: '财务部', position: '会计' },
  { id: 5, username: '[Mock] 赵六（坐席）', role: 'agent', is_active: false },
]

let mockConversations: Conversation[] = [
  { id: 1, title: '[Mock] VPN 连接不上怎么办', status: 'active', created_at: '2026-04-11T09:00:00Z', updated_at: '2026-04-11T09:30:00Z', ticket_id: null, ticket_status: null },
  { id: 2, title: '[Mock] 申请 Photoshop 软件授权', status: 'transferred', created_at: '2026-04-10T14:00:00Z', updated_at: '2026-04-10T15:00:00Z', ticket_id: 1, ticket_status: 'processing' },
  { id: 3, title: '[Mock] 电脑开不了机', status: 'closed', created_at: '2026-04-09T10:00:00Z', updated_at: '2026-04-09T11:00:00Z', ticket_id: 2, ticket_status: 'closed' },
  { id: 4, title: '[Mock] 办公室 WiFi 断连', status: 'active', created_at: '2026-04-08T08:00:00Z', updated_at: '2026-04-08T08:30:00Z', ticket_id: null, ticket_status: null },
]

const mockMessages: Record<number, Message[]> = {
  1: [
    { id: 1, role: 'user', content: '[Mock] VPN 连接不上怎么办？公司内网打不开。', sources: null, created_at: '2026-04-11T09:00:00Z' },
    { id: 2, role: 'assistant', content: '[Mock] 请按以下步骤排查：\n\n1. 检查网络连通性：确保本机能访问公网\n2. 重启 VPN 客户端\n3. 确认 VPN 服务器地址配置正确\n4. 联系 IT 确认账号是否在有效期内', sources: [{ chunk_id: 12, heading_path: '网络/VPN配置', content: '[Mock] VPN 连接失败时，首先检查...' }], created_at: '2026-04-11T09:00:10Z' },
    { id: 3, role: 'user', content: '[Mock] 试了还是不行，显示"认证失败"', sources: null, created_at: '2026-04-11T09:05:00Z' },
    { id: 4, role: 'assistant', content: '[Mock] 认证失败通常是以下原因：\n\n- 密码输入有误（注意大小写）\n- 账号已过期，需要联系 IT 部门重置\n- 多设备同时登录被限制\n\n建议联系 IT 帮台重置 VPN 账号密码。', sources: null, created_at: '2026-04-11T09:05:10Z' },
  ],
  2: [
    { id: 10, role: 'user', content: '[Mock] 我需要使用 Photoshop，怎么申请软件授权？', sources: null, created_at: '2026-04-10T14:00:00Z' },
    { id: 11, role: 'assistant', content: '[Mock] 软件申请流程：\n\n1. 登录 IT 自助门户\n2. 选择「软件申请」\n3. 填写业务用途说明\n4. 提交后等待主管审批', sources: [{ chunk_id: 5, heading_path: '软件/Adobe授权申请', content: '[Mock] Adobe 系列软件申请...' }], created_at: '2026-04-10T14:00:10Z' },
    { id: 12, role: 'agent', content: '[Mock] 您好，已收到您的工单，我来帮您处理 Photoshop 授权申请。请问您的工号是多少？', sources: null, created_at: '2026-04-10T14:30:00Z' },
  ],
  3: [
    { id: 20, role: 'user', content: '[Mock] 电脑按开机键没反应，指示灯也不亮', sources: null, created_at: '2026-04-09T10:00:00Z' },
    { id: 21, role: 'assistant', content: '[Mock] 这可能是硬件故障。请检查：\n\n1. 确认电源线连接\n2. 尝试更换电源插座\n3. 长按电源键 10 秒后再开机\n\n如仍无法启动，建议转人工处理。', sources: null, created_at: '2026-04-09T10:00:10Z' },
    { id: 22, role: 'agent', content: '[Mock] 已上门检查，确认电源模块故障，已提交维修申请，预计 2 个工作日内完成。', sources: null, created_at: '2026-04-09T10:30:00Z' },
  ],
  4: [
    { id: 30, role: 'user', content: '[Mock] 3楼办公室 WiFi 频繁断连，大概每隔10分钟就断一次', sources: null, created_at: '2026-04-08T08:00:00Z' },
    { id: 31, role: 'assistant', content: '[Mock] WiFi 频繁断连可能原因：\n\n- AP 接入点信号弱，建议靠近路由器\n- 设备 WiFi 驱动问题，可尝试更新驱动\n- 网络干扰，建议切换 5GHz 频段\n\n是否需要我帮您进一步排查？', sources: null, created_at: '2026-04-08T08:00:10Z' },
  ],
}

let mockTickets: Ticket[] = [
  { id: 1, conversation_id: 2, employee_id: 1, employee_name: '[Mock] 张三', agent_id: 2, agent_name: '[Mock] 李四（坐席）', status: 'processing', category: '流程类', intent_level1: 'IT问题', intent_level2: '软件申请', created_at: '2026-04-10T14:00:00Z', closed_at: null },
  { id: 2, conversation_id: 3, employee_id: 1, employee_name: '[Mock] 张三', agent_id: 2, agent_name: '[Mock] 李四（坐席）', status: 'closed', category: '故障类', intent_level1: 'IT问题', intent_level2: '硬件故障', created_at: '2026-04-09T10:00:00Z', closed_at: '2026-04-09T11:00:00Z' },
  { id: 3, conversation_id: 5, employee_id: 4, employee_name: '[Mock] 王五', agent_id: null, agent_name: null, status: 'pending', category: null, intent_level1: '权限问题', intent_level2: '软件权限', created_at: '2026-04-11T10:00:00Z', closed_at: null },
  { id: 4, conversation_id: 6, employee_id: 4, employee_name: '[Mock] 王五', agent_id: null, agent_name: null, status: 'pending', category: null, intent_level1: 'IT问题', intent_level2: '硬件故障', created_at: '2026-04-11T09:00:00Z', closed_at: null },
]

let mockDocuments: KnowledgeDocument[] = [
  { id: 1, filename: '[Mock] IT操作手册.md', status: 'completed', chunk_count: 42, qa_pair_count: 18, uploaded_at: '2026-04-10T09:00:00Z' },
  { id: 2, filename: '[Mock] 权限申请流程.md', status: 'completed', chunk_count: 15, qa_pair_count: 8, uploaded_at: '2026-04-10T10:00:00Z' },
]

// ── Auth ──────────────────────────────────────────────────
export function loginUser(username: string, _password: string): LoginResponse {
  const user = mockUsers.find(u => u.username.replace('[Mock] ', '') === username || u.username === username) || mockUsers[0]
  return {
    access_token: 'mock-token-' + user.role,
    token_type: 'bearer',
    user,
  }
}

export function registerUser(username: string, _password: string, role: string): User {
  const u: User = { id: ++_nextId, username: '[Mock] ' + username, role: role as UserRole, is_active: true, created_at: new Date().toISOString() }
  mockUsers.push(u)
  return u
}

export function getCurrentUser(): User {
  const stored = localStorage.getItem('user')
  if (stored) return JSON.parse(stored) as User
  return mockUsers[0]
}

// ── Conversations ─────────────────────────────────────────
export function listConversations(q?: string): PageData<Conversation> {
  let items = [...mockConversations].sort((a, b) => b.updated_at.localeCompare(a.updated_at))
  if (q) items = items.filter(c => c.title.includes(q))
  return { items, total: items.length, page: 1, page_size: 20 }
}

export function createConversation(): Conversation {
  const c: Conversation = {
    id: ++_nextId,
    title: '[Mock] 新对话',
    status: 'active',
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
    ticket_id: null,
    ticket_status: null,
  }
  mockConversations.unshift(c)
  mockMessages[c.id] = []
  return c
}

export function deleteConversation(id: number): void {
  mockConversations = mockConversations.filter(c => c.id !== id)
}

export function getConversationDetail(id: number): ConversationDetail {
  const conv = mockConversations.find(c => c.id === id)!
  return {
    conversation: { ...conv, ticket_id: conv.ticket_id, ticket_status: conv.ticket_status },
    messages: mockMessages[id] || [],
  }
}

export function closeConversation(id: number): void {
  const c = mockConversations.find(c => c.id === id)
  if (c) { c.status = 'closed'; c.updated_at = new Date().toISOString() }
}

export function transferConversation(id: number): { ticket_id: number; ticket_status: string; conversation_status: string } {
  const c = mockConversations.find(c => c.id === id)
  const ticketId = ++_nextId
  if (c) {
    c.status = 'transferred'
    c.ticket_id = ticketId
    c.ticket_status = 'pending'
    c.updated_at = new Date().toISOString()
  }
  const ticket: Ticket = {
    id: ticketId,
    conversation_id: id,
    employee_id: 1,
    employee_name: '[Mock] 张三',
    agent_id: null,
    status: 'pending',
    category: null,
    intent_level1: 'IT问题',
    intent_level2: '软件故障',
    created_at: new Date().toISOString(),
    closed_at: null,
  }
  mockTickets.unshift(ticket)
  return { ticket_id: ticketId, ticket_status: 'pending', conversation_status: 'transferred' }
}

// ── Tickets ───────────────────────────────────────────────
export function listTickets(status?: string): PageData<Ticket> {
  let items = status ? mockTickets.filter(t => t.status === status) : [...mockTickets]
  items.sort((a, b) => b.created_at.localeCompare(a.created_at))
  return { items, total: items.length, page: 1, page_size: 20 }
}

export function getTicketDetail(id: number): TicketDetail {
  const ticket = mockTickets.find(t => t.id === id)!
  return { ticket, messages: mockMessages[ticket.conversation_id] || [] }
}

export function acceptTicket(id: number): { ticket_id: number; status: string; agent_id: number } {
  const t = mockTickets.find(t => t.id === id)
  if (t) { t.status = 'processing'; t.agent_id = 2; t.agent_name = '[Mock] 李四（坐席）' }
  return { ticket_id: id, status: 'processing', agent_id: 2 }
}

export function closeTicket(id: number): { ticket_id: number; status: string; closed_at: string } {
  const t = mockTickets.find(t => t.id === id)
  const now = new Date().toISOString()
  if (t) {
    t.status = 'closed'
    t.closed_at = now
    const c = mockConversations.find(c => c.id === t.conversation_id)
    if (c) { c.status = 'closed'; c.ticket_status = 'closed' }
  }
  return { ticket_id: id, status: 'closed', closed_at: now }
}

export function sendAgentMessage(ticketId: number, content: string): Message {
  const t = mockTickets.find(t => t.id === ticketId)
  const msg: Message = {
    id: ++_nextId,
    conversation_id: t?.conversation_id,
    role: 'agent',
    content: '[Mock] ' + content,
    sources: null,
    created_at: new Date().toISOString(),
  }
  if (t) {
    if (!mockMessages[t.conversation_id]) mockMessages[t.conversation_id] = []
    mockMessages[t.conversation_id].push(msg)
  }
  return msg
}

export function setTicketCategory(id: number, category: TicketCategory): { ticket_id: number; category: TicketCategory } {
  const t = mockTickets.find(t => t.id === id)
  if (t) t.category = category
  return { ticket_id: id, category }
}

// ── Knowledge ─────────────────────────────────────────────
export function listDocuments(): PageData<KnowledgeDocument> {
  return { items: [...mockDocuments], total: mockDocuments.length, page: 1, page_size: 20 }
}

export function uploadDocument(filename: string): KnowledgeDocument {
  const doc: KnowledgeDocument = {
    id: ++_nextId,
    filename: '[Mock] ' + filename,
    status: 'processing',
    chunk_count: 0,
    qa_pair_count: 0,
    uploaded_at: new Date().toISOString(),
  }
  mockDocuments.unshift(doc)
  // simulate completion after 3s
  setTimeout(() => {
    const d = mockDocuments.find(d => d.id === doc.id)
    if (d) { d.status = 'completed'; d.chunk_count = Math.floor(Math.random() * 30 + 10); d.qa_pair_count = Math.floor(Math.random() * 10 + 5) }
  }, 3000)
  return doc
}

export function deleteDocument(id: number): void {
  mockDocuments = mockDocuments.filter(d => d.id !== id)
}

export function getDocumentStatus(id: number): KnowledgeDocument & { progress: Record<string, string> } {
  const doc = mockDocuments.find(d => d.id === id)!
  return {
    ...doc,
    progress: { vector: 'completed', keyword: 'completed', metadata: 'completed', qa: doc.status === 'completed' ? 'completed' : 'processing' },
  }
}

// ── Users ─────────────────────────────────────────────────
export function listUsers(role?: string): PageData<User> {
  let items = role ? mockUsers.filter(u => u.role === role) : [...mockUsers]
  return { items, total: items.length, page: 1, page_size: 20 }
}

export function createUser(username: string, role: UserRole): User {
  const u: User = { id: ++_nextId, username: '[Mock] ' + username, role, is_active: true, created_at: new Date().toISOString() }
  mockUsers.push(u)
  return u
}

export function setUserStatus(id: number, isActive: boolean): { user_id: number; is_active: boolean } {
  const u = mockUsers.find(u => u.id === id)
  if (u) u.is_active = isActive
  return { user_id: id, is_active: isActive }
}

// ── Statistics ────────────────────────────────────────────
export function getStatistics(): Statistics {
  return {
    period: { start: '2026-03-12', end: '2026-04-11' },
    metrics: {
      total_conversations: 128,
      total_tickets: 38,
      self_service_rate: 0.703,
      transfer_rate: 0.297,
      avg_ticket_resolve_minutes: 42.5,
    },
    daily_trend: [
      { date: '04-05', conversations: 8, tickets: 2 },
      { date: '04-06', conversations: 11, tickets: 4 },
      { date: '04-07', conversations: 9, tickets: 3 },
      { date: '04-08', conversations: 14, tickets: 5 },
      { date: '04-09', conversations: 12, tickets: 4 },
      { date: '04-10', conversations: 10, tickets: 3 },
      { date: '04-11', conversations: 9, tickets: 2 },
    ],
    category_distribution: [
      { category: '故障类', count: 18 },
      { category: '权限类', count: 11 },
      { category: '流程类', count: 6 },
      { category: '咨询类', count: 3 },
    ],
  }
}
