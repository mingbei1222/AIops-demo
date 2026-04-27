<template>
  <div class="employee-root">
    <!-- Left sidebar -->
    <aside class="sidebar">
      <div class="sidebar-header">
        <div class="sidebar-logo">
          <div class="logo-icon">
            <svg width="26" height="26" viewBox="0 0 28 28" fill="none">
              <rect width="28" height="28" rx="8" fill="var(--primary)" />
              <path d="M8 14c0-3.31 2.69-6 6-6s6 2.69 6 6-2.69 6-6 6-6-2.69-6-6z" fill="white" fill-opacity="0.9"/>
              <path d="M14 11v6M11 14h6" stroke="var(--primary)" stroke-width="1.5" stroke-linecap="round"/>
            </svg>
          </div>
          <span class="logo-name">智能客服</span>
        </div>
        <button class="btn-icon" @click="auth.logout()" title="退出">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9"/>
          </svg>
        </button>
      </div>

      <div class="search-wrap">
        <div class="search-box">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
          </svg>
          <input v-model="searchQuery" placeholder="搜索对话" @input="handleSearch" />
          <button v-if="searchQuery" class="clear-btn" @click="clearSearch">✕</button>
        </div>
      </div>

      <button class="btn btn-primary new-conv-btn" @click="handleNewConversation">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
        新建对话
      </button>

      <div class="conv-list" ref="convListEl">
        <div
          v-for="conv in convStore.list"
          :key="conv.id"
          class="conv-item"
          :class="{ active: convStore.activeId === conv.id }"
          @click="selectConv(conv.id)"
        >
          <div class="conv-item-top">
            <span class="conv-title">{{ conv.title.replace('[Mock] ', '') || '新对话' }}</span>
            <span class="conv-dot" :class="conv.status" />
          </div>
          <div class="conv-item-bottom">
            <span class="conv-date">{{ formatRelative(conv.updated_at) }}</span>
            <span v-if="conv.ticket_status" class="conv-ticket-badge" :class="conv.ticket_status">
              {{ ticketStatusLabel[conv.ticket_status] }}
            </span>
          </div>
          <button
            class="conv-delete-btn"
            :disabled="conv.status === 'transferred' && conv.ticket_status === 'processing'"
            @click.stop="handleDeleteConv(conv.id, conv)"
            title="删除对话"
          >
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/>
            </svg>
          </button>
        </div>
        <div v-if="convStore.list.length === 0" class="conv-empty">
          {{ searchQuery ? '没有匹配的对话' : '暂无对话' }}
        </div>
      </div>
    </aside>

    <!-- Right chat area -->
    <main class="chat-area">
      <!-- No conversation selected -->
      <div v-if="!convStore.activeId" class="chat-empty">
        <div class="chat-empty-icon">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--text-tertiary)">
            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
          </svg>
        </div>
        <h3>选择或新建对话</h3>
        <p>从左侧选择对话，或点击「新建对话」开始提问</p>
        <button class="btn btn-primary" style="margin-top:20px" @click="handleNewConversation">新建对话</button>
      </div>

      <template v-else>
        <!-- Chat header -->
        <div class="chat-header">
          <div class="chat-header-info">
            <h3>{{ (convStore.activeConv?.title || '新对话').replace('[Mock] ', '') }}</h3>
            <div v-if="convStore.activeConv?.ticket_id" class="ticket-status-bar">
              <span class="status-dot" :class="convStore.activeConv.ticket_status || ''" />
              <span class="ticket-status-text">
                工单 #{{ convStore.activeConv.ticket_id }} · {{ ticketStatusLabel[convStore.activeConv.ticket_status || ''] }}
              </span>
            </div>
          </div>
          <div class="header-meta">
            <span class="conv-status-badge" :class="convStore.activeConv?.status">
              {{ convStatusLabel[convStore.activeConv?.status || 'active'] }}
            </span>
          </div>
        </div>

        <!-- Messages -->
        <div class="messages-wrap" ref="messagesEl">
          <div v-if="convStore.loading" class="messages-loading">加载中…</div>
          <template v-else>
            <div
              v-for="msg in convStore.messages"
              :key="msg.id"
              class="msg-row"
              :class="msg.role"
            >
              <div v-if="msg.role !== 'user'" class="msg-avatar">
                <span v-if="msg.role === 'assistant'">AI</span>
                <span v-else>坐</span>
              </div>
              <div class="msg-bubble-wrap">
                <div class="msg-bubble" :class="msg.role">
                  <div class="msg-content" v-html="renderContent(msg.content)" />
                </div>
                <div v-if="msg.sources && msg.sources.length" class="sources-card">
                  <div class="sources-header">
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>
                    <span>引用来源</span>
                  </div>
                  <div v-for="(s, i) in msg.sources" :key="i" class="source-item">
                    <span class="source-path">{{ s.heading_path.replace('[Mock] ', '') }}</span>
                  </div>
                </div>
              </div>
              <div v-if="msg.role === 'user'" class="msg-avatar user-avatar">
                {{ userAvatarChar }}
              </div>
            </div>
            <!-- AI streaming cursor -->
            <div v-if="convStore.aiStreaming" class="streaming-indicator">
              <span class="dot-pulse" /><span class="dot-pulse" /><span class="dot-pulse" />
            </div>
          </template>
        </div>

        <!-- Input area -->
        <div class="input-area">
          <div v-if="isReadonly" class="readonly-bar">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
            <span v-if="convStore.activeConv?.status === 'closed'">对话已结束</span>
            <span v-else>工单进行中，等待坐席处理…</span>
          </div>
          <template v-else>
            <div class="input-row">
              <input
                v-model="inputText"
                class="input chat-input"
                placeholder="输入问题，按 Enter 发送…"
                :disabled="convStore.aiStreaming"
                @keydown.enter.exact.prevent="handleSend"
              />
              <button
                class="btn btn-primary send-btn"
                :disabled="!inputText.trim() || convStore.aiStreaming"
                @click="handleSend"
              >
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>
              </button>
            </div>
            <div class="action-btns">
              <button class="btn btn-secondary btn-sm" @click="handleClose">
                <span class="status-dot closed" />
                结束对话
              </button>
              <button class="btn btn-secondary btn-sm" @click="handleTransfer">
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/></svg>
                转人工
              </button>
            </div>
          </template>
        </div>
      </template>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, nextTick, watch, onMounted } from 'vue'
import { useConversationStore } from '@/stores/conversation'
import { useAuthStore } from '@/stores/auth'
import type { Conversation } from '@/types'

const convStore = useConversationStore()
const auth = useAuthStore()

const searchQuery = ref('')
const inputText = ref('')
const messagesEl = ref<HTMLElement | null>(null)
const convListEl = ref<HTMLElement | null>(null)

const userAvatarChar = computed(() =>
  (auth.user?.username?.replace('[Mock] ', '') || 'U')[0].toUpperCase()
)

const isReadonly = computed(() =>
  convStore.activeConv?.status === 'closed' ||
  convStore.activeConv?.status === 'transferred'
)

const ticketStatusLabel: Record<string, string> = {
  pending: '待处理',
  processing: '处理中',
  closed: '已结束',
}

const convStatusLabel: Record<string, string> = {
  active: '进行中',
  transferred: '已转人工',
  closed: '已结束',
}

onMounted(() => convStore.fetchList())

watch(() => convStore.messages, () => {
  nextTick(() => {
    if (messagesEl.value) {
      messagesEl.value.scrollTop = messagesEl.value.scrollHeight
    }
  })
}, { deep: true })

async function handleSearch() {
  await convStore.fetchList(searchQuery.value || undefined)
}

function clearSearch() {
  searchQuery.value = ''
  convStore.fetchList()
}

async function handleNewConversation() {
  await convStore.newConversation()
}

async function selectConv(id: number) {
  await convStore.selectConversation(id)
}

async function handleDeleteConv(id: number, conv: Conversation) {
  if (conv.status === 'transferred' && conv.ticket_status === 'processing') return
  if (!confirm('确认删除该对话？')) return
  await convStore.deleteConversation(id)
}

async function handleSend() {
  const text = inputText.value.trim()
  if (!text || convStore.aiStreaming) return
  inputText.value = ''
  await convStore.sendMessage(text)
}

async function handleClose() {
  if (!confirm('确认结束对话？结束后对话将变为只读。')) return
  await convStore.closeConversation()
}

async function handleTransfer() {
  if (!confirm('确认转人工？工单将创建并发送给坐席。')) return
  await convStore.transferToAgent()
}

function renderContent(text: string): string {
  return text
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/\n/g, '<br>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
}

function formatRelative(iso: string): string {
  const diff = Date.now() - new Date(iso).getTime()
  const m = Math.floor(diff / 60000)
  if (m < 1) return '刚刚'
  if (m < 60) return `${m} 分钟前`
  const h = Math.floor(m / 60)
  if (h < 24) return `${h} 小时前`
  return iso.slice(0, 10)
}
</script>

<style scoped>
.employee-root {
  display: flex;
  height: 100vh;
  background: var(--bg);
  overflow: hidden;
}

/* ── Sidebar ── */
.sidebar {
  width: 280px;
  flex-shrink: 0;
  background: var(--surface);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  height: 100vh;
  overflow: hidden;
}
.sidebar-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 14px 12px;
}
.sidebar-logo { display: flex; align-items: center; gap: 8px; }
.logo-name { font-size: 14px; font-weight: 600; color: var(--text-primary); }

.search-wrap { padding: 0 12px 10px; }
.search-box {
  display: flex;
  align-items: center;
  gap: 8px;
  background: var(--surface2);
  border-radius: var(--radius-pill);
  padding: 7px 12px;
  color: var(--text-tertiary);
}
.search-box input {
  flex: 1;
  border: none;
  background: transparent;
  outline: none;
  font-size: 13px;
  color: var(--text-primary);
  font-family: inherit;
}
.search-box input::placeholder { color: var(--text-tertiary); }
.clear-btn { background: none; border: none; cursor: pointer; color: var(--text-tertiary); font-size: 11px; padding: 0; }

.new-conv-btn { margin: 0 12px 12px; width: calc(100% - 24px); justify-content: center; }

.conv-list {
  flex: 1;
  overflow-y: auto;
  padding: 0 6px 12px;
}
.conv-item {
  padding: 10px 10px;
  border-radius: var(--radius-md);
  cursor: pointer;
  position: relative;
  transition: background 0.12s;
  margin-bottom: 1px;
}
.conv-item:hover { background: var(--surface2); }
.conv-item:hover .conv-delete-btn { opacity: 1; }
.conv-item.active { background: var(--primary-surface); }

.conv-item-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 4px;
}
.conv-title {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  flex: 1;
}
.conv-dot { width: 6px; height: 6px; border-radius: 50%; flex-shrink: 0; }
.conv-dot.active { background: var(--success); }
.conv-dot.transferred { background: var(--primary-light); }
.conv-dot.closed { background: var(--text-tertiary); }

.conv-item-bottom { display: flex; align-items: center; justify-content: space-between; }
.conv-date { font-size: 11px; color: var(--text-tertiary); }
.conv-ticket-badge {
  font-size: 10px;
  padding: 1px 6px;
  border-radius: var(--radius-pill);
  font-weight: 500;
}
.conv-ticket-badge.pending { background: var(--warning-surface); color: #92400e; }
.conv-ticket-badge.processing { background: var(--primary-surface); color: var(--primary); }
.conv-ticket-badge.closed { background: var(--surface2); color: var(--text-tertiary); }

.conv-delete-btn {
  position: absolute;
  right: 8px;
  top: 50%;
  transform: translateY(-50%);
  opacity: 0;
  background: none;
  border: none;
  cursor: pointer;
  color: var(--text-tertiary);
  padding: 4px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  transition: all 0.12s;
}
.conv-delete-btn:hover { background: var(--error-surface); color: var(--error); }
.conv-delete-btn:disabled { cursor: not-allowed; opacity: 0.3; }

.conv-empty { text-align: center; padding: 40px 16px; color: var(--text-tertiary); font-size: 13px; }

/* ── Chat Area ── */
.chat-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  height: 100vh;
  overflow: hidden;
  background: var(--surface);
  min-width: 0;
}

.chat-empty {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: var(--text-tertiary);
  gap: 8px;
}
.chat-empty h3 { color: var(--text-primary); font-size: 17px; }
.chat-empty p { font-size: 14px; }

.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 24px;
  border-bottom: 1px solid var(--border);
  flex-shrink: 0;
}
.chat-header-info h3 { font-size: 16px; font-weight: 600; margin-bottom: 2px; }
.ticket-status-bar {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 3px;
}
.ticket-status-text { font-size: 12px; }
.conv-status-badge {
  font-size: 12px;
  padding: 3px 10px;
  border-radius: var(--radius-pill);
  font-weight: 500;
}
.conv-status-badge.active { background: var(--success-surface); color: #15803d; }
.conv-status-badge.transferred { background: var(--primary-surface); color: var(--primary); }
.conv-status-badge.closed { background: var(--surface2); color: var(--text-secondary); }

/* Messages */
.messages-wrap {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 20px;
  min-height: 0;
}
.messages-loading { color: var(--text-tertiary); text-align: center; margin-top: 40px; font-size: 14px; }

.msg-row {
  display: flex;
  align-items: flex-end;
  gap: 10px;
}
.msg-row.user { flex-direction: row-reverse; }

.msg-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: var(--primary-surface);
  color: var(--primary);
  font-size: 11px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.msg-avatar.user-avatar {
  background: var(--primary);
  color: #fff;
}

.msg-bubble-wrap { max-width: 65%; display: flex; flex-direction: column; gap: 6px; }
.msg-row.user .msg-bubble-wrap { align-items: flex-end; }

.msg-bubble {
  padding: 12px 16px;
  border-radius: var(--radius-lg);
  font-size: 14px;
  line-height: 1.65;
  word-break: break-word;
}
.msg-bubble.user {
  background: var(--primary);
  color: #fff;
  border-bottom-right-radius: 4px;
}
.msg-bubble.assistant {
  background: var(--ai-bubble);
  color: var(--text-primary);
  border-bottom-left-radius: 4px;
}
.msg-bubble.agent {
  background: var(--agent-bubble);
  color: var(--text-primary);
  border-bottom-left-radius: 4px;
}

.sources-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  padding: 8px 12px;
  font-size: 12px;
}
.sources-header {
  display: flex;
  align-items: center;
  gap: 5px;
  color: var(--text-secondary);
  font-weight: 500;
  margin-bottom: 4px;
}
.source-item { padding: 2px 0; }
.source-path { color: var(--primary); }

.streaming-indicator {
  display: flex;
  align-items: center;
  gap: 5px;
  padding: 8px 14px;
  background: var(--ai-bubble);
  border-radius: var(--radius-lg);
  width: fit-content;
  margin-left: 42px;
}
.dot-pulse {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--text-tertiary);
  animation: pulse 1.2s ease-in-out infinite;
}
.dot-pulse:nth-child(2) { animation-delay: 0.2s; }
.dot-pulse:nth-child(3) { animation-delay: 0.4s; }
@keyframes pulse { 0%, 80%, 100% { transform: scale(0.7); opacity: 0.5; } 40% { transform: scale(1); opacity: 1; } }

/* Input area */
.input-area {
  padding: 16px 20px;
  border-top: 1px solid var(--border);
  background: var(--surface);
  flex-shrink: 0;
}
.readonly-bar {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 12px;
  background: var(--surface2);
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  font-size: 13px;
}
.input-row {
  display: flex;
  gap: 10px;
  margin-bottom: 10px;
}
.chat-input { border-radius: var(--radius-pill); padding: 10px 18px; }
.send-btn { width: 42px; height: 42px; padding: 0; border-radius: 50%; flex-shrink: 0; }
.action-btns { display: flex; gap: 8px; }
</style>
