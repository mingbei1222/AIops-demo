<template>
  <div class="agent-root">
    <!-- Left: Ticket list -->
    <aside class="ticket-sidebar">
      <div class="sidebar-header">
        <div class="sidebar-logo">
          <svg width="26" height="26" viewBox="0 0 28 28" fill="none">
            <rect width="28" height="28" rx="8" fill="var(--primary)" />
            <path d="M8 14c0-3.31 2.69-6 6-6s6 2.69 6 6-2.69 6-6 6-6-2.69-6-6z" fill="white" fill-opacity="0.9"/>
            <path d="M14 11v6M11 14h6" stroke="var(--primary)" stroke-width="1.5" stroke-linecap="round"/>
          </svg>
          <span class="logo-name">坐席工作台</span>
        </div>
        <button class="btn-icon" @click="auth.logout()" title="退出">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9"/>
          </svg>
        </button>
      </div>

      <div class="ticket-tabs">
        <button
          v-for="tab in tabs" :key="tab.value"
          class="ticket-tab"
          :class="{ active: activeTab === tab.value }"
          @click="activeTab = tab.value"
        >
          {{ tab.label }}
          <span v-if="tab.count > 0" class="tab-badge">{{ tab.count }}</span>
        </button>
      </div>

      <div class="ticket-list">
        <div
          v-for="ticket in currentTabList"
          :key="ticket.id"
          class="ticket-item"
          :class="{ active: ticketStore.activeTicket?.id === ticket.id }"
          @click="selectTicket(ticket.id)"
        >
          <div class="ticket-item-top">
            <span class="ticket-employee">{{ ticket.employee_name.replace('[Mock] ', '') }}</span>
            <span class="ticket-status-dot status-dot" :class="ticket.status" />
          </div>
          <div class="ticket-item-mid">
            <span class="ticket-id">#{{ ticket.id }}</span>
            <span class="ticket-intent">{{ ticket.intent_level2 || '—' }}</span>
          </div>
          <div class="ticket-item-bottom">
            <span class="ticket-date">{{ formatDate(ticket.created_at) }}</span>
            <span v-if="ticket.category" class="ticket-category-badge">{{ ticket.category }}</span>
          </div>
        </div>
        <div v-if="currentTabList.length === 0" class="ticket-empty">暂无工单</div>
      </div>
    </aside>

    <!-- Middle: Conversation -->
    <main class="conv-area" v-if="ticketStore.activeTicket">
      <!-- Header -->
      <div class="conv-header">
        <div class="conv-header-info">
          <div class="conv-employee-name">{{ ticketStore.activeTicket.employee_name.replace('[Mock] ', '') }}</div>
          <div class="conv-meta">
            <span class="ticket-id-tag">#{{ ticketStore.activeTicket.id }}</span>
            <span class="status-dot" :class="ticketStore.activeTicket.status" />
            <span class="status-label">{{ statusLabel[ticketStore.activeTicket.status] }}</span>
            <span v-if="ticketStore.activeTicket.intent_level2" class="intent-tag">{{ ticketStore.activeTicket.intent_level2 }}</span>
          </div>
        </div>
        <div class="conv-header-actions">
          <button
            v-if="ticketStore.activeTicket.status === 'pending'"
            class="btn btn-primary btn-sm"
            @click="handleAccept"
          >接单</button>
          <button
            v-if="ticketStore.activeTicket.status === 'processing'"
            class="btn btn-dark btn-sm"
            @click="handleClose"
          >结束工单</button>
          <span v-if="ticketStore.activeTicket.status === 'closed'" class="badge badge-gray">已结束</span>
        </div>
      </div>

      <!-- Messages -->
      <div class="messages-wrap" ref="msgEl">
        <div v-if="ticketStore.loading" class="loading-text">加载中…</div>
        <template v-else>
          <div
            v-for="msg in ticketStore.messages"
            :key="msg.id"
            class="msg-row"
            :class="msg.role"
          >
            <div v-if="msg.role !== 'user'" class="msg-avatar-tag">
              <span v-if="msg.role === 'assistant'">AI</span>
              <span v-else>坐</span>
            </div>
            <div class="msg-bubble" :class="msg.role" v-html="renderContent(msg.content)" />
            <div v-if="msg.role === 'user'" class="msg-avatar-tag user">员</div>
          </div>
        </template>
      </div>

      <!-- Agent input (only when processing) -->
      <div class="agent-input-area">
        <template v-if="ticketStore.activeTicket.status === 'processing'">
          <div class="agent-input-row">
            <input
              v-model="replyText"
              class="input"
              placeholder="输入回复内容，按 Enter 发送…"
              @keydown.enter.prevent="handleSendReply"
            />
            <button class="btn btn-primary send-btn" :disabled="!replyText.trim()" @click="handleSendReply">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>
            </button>
          </div>
        </template>
        <div v-else-if="ticketStore.activeTicket.status === 'pending'" class="readonly-hint">
          请先「接单」后才能回复
        </div>
        <div v-else class="readonly-hint">工单已结束</div>
      </div>
    </main>

    <!-- Middle: Empty state -->
    <main class="conv-area conv-empty-area" v-else>
      <div class="conv-empty">
        <svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--text-tertiary)">
          <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/>
        </svg>
        <h3>选择工单开始处理</h3>
        <p>从左侧选择一个工单</p>
      </div>
    </main>

    <!-- Right: Info panel -->
    <aside class="info-panel">
      <div class="info-tabs">
        <button
          v-for="tab in infoTabs" :key="tab.value"
          class="info-tab"
          :class="{ active: activeInfoTab === tab.value }"
          @click="activeInfoTab = tab.value"
        >{{ tab.label }}</button>
      </div>

      <!-- AI Assist -->
      <div v-if="activeInfoTab === 'ai'" class="info-body">
        <div class="ai-assist-area">
          <div v-if="ticketStore.aiSuggestion || ticketStore.aiStreaming" class="ai-suggestion">
            <div class="ai-suggestion-label">AI 建议回复</div>
            <div class="ai-suggestion-text" v-html="renderContent(ticketStore.aiSuggestion)" />
            <div v-if="ticketStore.aiStreaming" class="streaming-dots">
              <span class="dot-pulse" /><span class="dot-pulse" /><span class="dot-pulse" />
            </div>
          </div>
          <div v-else class="ai-placeholder">
            <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" style="color:var(--text-tertiary)">
              <path d="M12 2a10 10 0 1 0 10 10H12z"/><path d="M12 6v6l4 2"/>
            </svg>
            <p>点击下方按钮获取 AI 建议</p>
          </div>
        </div>
        <div class="ai-actions">
          <button
            class="btn btn-secondary btn-sm"
            :disabled="ticketStore.aiStreaming || !ticketStore.activeTicket"
            @click="ticketStore.fetchAiAssist()"
          >
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21.5 2v6h-6M2.5 22v-6h6M2 11.5a10 10 0 0 1 18.8-4.3M22 12.5a10 10 0 0 1-18.8 4.2"/></svg>
            获取 AI 建议
          </button>
          <button
            v-if="ticketStore.aiSuggestion && !ticketStore.aiStreaming"
            class="btn btn-primary btn-sm"
            @click="adoptSuggestion"
          >采用此建议</button>
        </div>
      </div>

      <!-- Category -->
      <div v-if="activeInfoTab === 'category'" class="info-body">
        <div class="category-section">
          <div class="section-label">工单分类</div>
          <div class="category-grid">
            <button
              v-for="cat in categories" :key="cat"
              class="category-btn"
              :class="{ active: ticketStore.activeTicket?.category === cat }"
              @click="handleSetCategory(cat)"
            >{{ cat }}</button>
          </div>
        </div>
        <div v-if="ticketStore.activeTicket?.intent_level1" class="intent-info">
          <div class="section-label">AI 识别意图</div>
          <div class="intent-badges">
            <span class="badge badge-primary">{{ ticketStore.activeTicket.intent_level1 }}</span>
            <span v-if="ticketStore.activeTicket.intent_level2" class="badge badge-gray">{{ ticketStore.activeTicket.intent_level2 }}</span>
          </div>
        </div>
      </div>

      <!-- User info -->
      <div v-if="activeInfoTab === 'user'" class="info-body">
        <template v-if="ticketStore.activeTicket">
          <div class="user-info-card">
            <div class="user-avatar-lg">{{ ticketStore.activeTicket.employee_name.replace('[Mock] ', '')[0] }}</div>
            <div class="user-detail">
              <div class="user-detail-name">{{ ticketStore.activeTicket.employee_name.replace('[Mock] ', '') }}</div>
              <div class="user-detail-role">员工</div>
            </div>
          </div>
          <div class="info-row">
            <span class="info-label">工单状态</span>
            <span class="info-value">{{ statusLabel[ticketStore.activeTicket.status] }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">创建时间</span>
            <span class="info-value">{{ ticketStore.activeTicket.created_at.slice(0, 10) }}</span>
          </div>
          <div v-if="ticketStore.activeTicket.category" class="info-row">
            <span class="info-label">工单分类</span>
            <span class="info-value">{{ ticketStore.activeTicket.category }}</span>
          </div>
        </template>
      </div>
    </aside>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch, nextTick } from 'vue'
import { useTicketStore } from '@/stores/ticket'
import { useAuthStore } from '@/stores/auth'
import type { Ticket, TicketCategory } from '@/types'

const ticketStore = useTicketStore()
const auth = useAuthStore()

const activeTab = ref<'pending' | 'processing' | 'closed'>('pending')
const activeInfoTab = ref<'ai' | 'category' | 'user'>('ai')
const replyText = ref('')
const msgEl = ref<HTMLElement | null>(null)

const tabs = computed(() => [
  { value: 'pending', label: '待处理', count: ticketStore.pendingList.length },
  { value: 'processing', label: '处理中', count: ticketStore.processingList.length },
  { value: 'closed', label: '已结束', count: 0 },
])

const infoTabs = [
  { value: 'ai', label: 'AI 辅助' },
  { value: 'category', label: '填单分类' },
  { value: 'user', label: '用户信息' },
]

const categories: TicketCategory[] = ['故障类', '流程类', '权限类', '咨询类']

const statusLabel: Record<string, string> = {
  pending: '待处理',
  processing: '处理中',
  closed: '已结束',
}

const currentTabList = computed<Ticket[]>(() => {
  if (activeTab.value === 'pending') return ticketStore.pendingList
  if (activeTab.value === 'processing') return ticketStore.processingList
  return ticketStore.closedList
})

onMounted(() => ticketStore.fetchAll())

watch(() => ticketStore.messages, () => {
  nextTick(() => { if (msgEl.value) msgEl.value.scrollTop = msgEl.value.scrollHeight })
}, { deep: true })

async function selectTicket(id: number) {
  await ticketStore.selectTicket(id)
  activeInfoTab.value = 'ai'
}

async function handleAccept() {
  if (!ticketStore.activeTicket) return
  await ticketStore.accept(ticketStore.activeTicket.id)
  activeTab.value = 'processing'
}

async function handleClose() {
  if (!ticketStore.activeTicket) return
  if (!confirm('确认结束工单？')) return
  await ticketStore.close(ticketStore.activeTicket.id)
  activeTab.value = 'closed'
}

async function handleSendReply() {
  const text = replyText.value.trim()
  if (!text) return
  replyText.value = ''
  await ticketStore.sendMessage(text)
}

async function handleSetCategory(cat: TicketCategory) {
  await ticketStore.setCategory(cat)
}

function adoptSuggestion() {
  replyText.value = ticketStore.aiSuggestion.replace('[Mock] 建议回复：\n\n', '')
}

function formatDate(iso: string): string {
  return iso.slice(0, 10)
}

function renderContent(text: string): string {
  return text
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/\n/g, '<br>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
}
</script>

<style scoped>
.agent-root {
  display: flex;
  height: 100vh;
  background: var(--bg);
  overflow: hidden;
}

/* ── Ticket sidebar ── */
.ticket-sidebar {
  width: 260px;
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
  padding: 16px 14px 10px;
  flex-shrink: 0;
}
.sidebar-logo { display: flex; align-items: center; gap: 8px; }
.logo-name { font-size: 13px; font-weight: 600; color: var(--text-primary); }

.ticket-tabs {
  display: flex;
  padding: 0 10px;
  border-bottom: 1px solid var(--border);
  flex-shrink: 0;
}
.ticket-tab {
  flex: 1;
  background: none;
  border: none;
  padding: 9px 4px;
  font-size: 12px;
  font-weight: 500;
  color: var(--text-secondary);
  cursor: pointer;
  border-bottom: 2px solid transparent;
  margin-bottom: -1px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  transition: all 0.15s;
  font-family: inherit;
}
.ticket-tab.active { color: var(--primary); border-bottom-color: var(--primary); }
.tab-badge {
  background: var(--error);
  color: #fff;
  font-size: 10px;
  font-weight: 600;
  padding: 1px 5px;
  border-radius: var(--radius-pill);
  min-width: 16px;
  text-align: center;
}

.ticket-list { flex: 1; overflow-y: auto; padding: 6px; }
.ticket-item {
  padding: 10px 12px;
  border-radius: var(--radius-md);
  cursor: pointer;
  margin-bottom: 2px;
  transition: background 0.12s;
  border-left: 2px solid transparent;
}
.ticket-item:hover { background: var(--surface2); }
.ticket-item.active { background: var(--primary-surface); border-left-color: var(--primary); }

.ticket-item-top { display: flex; align-items: center; justify-content: space-between; margin-bottom: 4px; }
.ticket-employee { font-size: 13px; font-weight: 500; color: var(--text-primary); }
.ticket-status-dot { width: 6px; height: 6px; border-radius: 50%; }

.ticket-item-mid { display: flex; align-items: center; gap: 6px; margin-bottom: 4px; }
.ticket-id { font-size: 11px; color: var(--text-tertiary); }
.ticket-intent { font-size: 12px; color: var(--text-secondary); }

.ticket-item-bottom { display: flex; align-items: center; justify-content: space-between; }
.ticket-date { font-size: 11px; color: var(--text-tertiary); }
.ticket-category-badge {
  font-size: 10px;
  padding: 1px 6px;
  border-radius: var(--radius-pill);
  background: var(--primary-surface);
  color: var(--primary);
  font-weight: 500;
}

.ticket-empty { text-align: center; padding: 40px 12px; color: var(--text-tertiary); font-size: 13px; }

/* ── Conversation area ── */
.conv-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  height: 100vh;
  overflow: hidden;
  background: var(--surface);
  border-right: 1px solid var(--border);
  min-width: 0;
}
.conv-empty-area { align-items: center; justify-content: center; }
.conv-empty { display: flex; flex-direction: column; align-items: center; gap: 8px; color: var(--text-tertiary); }
.conv-empty h3 { color: var(--text-primary); font-size: 16px; }
.conv-empty p { font-size: 13px; }

.conv-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 20px;
  border-bottom: 1px solid var(--border);
  flex-shrink: 0;
}
.conv-employee-name { font-size: 15px; font-weight: 600; margin-bottom: 4px; }
.conv-meta { display: flex; align-items: center; gap: 8px; }
.ticket-id-tag { font-size: 12px; color: var(--text-tertiary); }
.status-label { font-size: 12px; color: var(--text-secondary); }
.intent-tag {
  font-size: 11px;
  padding: 1px 8px;
  border-radius: var(--radius-pill);
  background: var(--surface2);
  color: var(--text-secondary);
}

.messages-wrap {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  min-height: 0;
}
.loading-text { color: var(--text-tertiary); font-size: 13px; text-align: center; }

.msg-row { display: flex; align-items: flex-end; gap: 8px; }
.msg-row.user { flex-direction: row-reverse; }

.msg-avatar-tag {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: var(--primary-surface);
  color: var(--primary);
  font-size: 10px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.msg-avatar-tag.user { background: var(--surface2); color: var(--text-secondary); }

.msg-bubble {
  max-width: 68%;
  padding: 10px 14px;
  border-radius: var(--radius-lg);
  font-size: 13px;
  line-height: 1.6;
  word-break: break-word;
}
.msg-bubble.user { background: var(--primary); color: #fff; border-bottom-right-radius: 4px; }
.msg-bubble.assistant { background: var(--ai-bubble); color: var(--text-primary); border-bottom-left-radius: 4px; }
.msg-bubble.agent { background: var(--agent-bubble); color: var(--text-primary); border-bottom-left-radius: 4px; }

.agent-input-area {
  padding: 14px 16px;
  border-top: 1px solid var(--border);
  flex-shrink: 0;
}
.agent-input-row { display: flex; gap: 8px; }
.agent-input-row .input { border-radius: var(--radius-pill); }
.send-btn { width: 38px; height: 38px; padding: 0; border-radius: 50%; flex-shrink: 0; }
.readonly-hint { text-align: center; padding: 10px; color: var(--text-tertiary); font-size: 13px; }

/* ── Right info panel ── */
.info-panel {
  width: 270px;
  flex-shrink: 0;
  background: var(--surface2);
  display: flex;
  flex-direction: column;
  height: 100vh;
  overflow: hidden;
}
.info-tabs {
  display: flex;
  border-bottom: 1px solid var(--border);
  background: var(--surface);
  flex-shrink: 0;
}
.info-tab {
  flex: 1;
  background: none;
  border: none;
  padding: 12px 4px;
  font-size: 12px;
  font-weight: 500;
  color: var(--text-secondary);
  cursor: pointer;
  border-bottom: 2px solid transparent;
  margin-bottom: -1px;
  font-family: inherit;
  transition: all 0.15s;
}
.info-tab.active { color: var(--primary); border-bottom-color: var(--primary); }

.info-body {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.ai-assist-area { flex: 1; }
.ai-suggestion {
  background: var(--surface);
  border-radius: var(--radius-md);
  padding: 12px;
  margin-bottom: 12px;
}
.ai-suggestion-label { font-size: 11px; font-weight: 600; color: var(--text-tertiary); text-transform: uppercase; letter-spacing: 0.04em; margin-bottom: 8px; }
.ai-suggestion-text { font-size: 13px; color: var(--text-primary); line-height: 1.6; }

.ai-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 40px 16px;
  color: var(--text-tertiary);
  text-align: center;
}
.ai-placeholder p { font-size: 13px; }

.ai-actions { display: flex; gap: 8px; flex-wrap: wrap; }
.streaming-dots { display: flex; gap: 4px; margin-top: 8px; }
.dot-pulse { width: 5px; height: 5px; border-radius: 50%; background: var(--text-tertiary); animation: pulse 1.2s ease-in-out infinite; }
.dot-pulse:nth-child(2) { animation-delay: 0.2s; }
.dot-pulse:nth-child(3) { animation-delay: 0.4s; }
@keyframes pulse { 0%, 80%, 100% { opacity: 0.4; transform: scale(0.8); } 40% { opacity: 1; transform: scale(1); } }

.category-section {}
.section-label { font-size: 11px; font-weight: 600; color: var(--text-tertiary); text-transform: uppercase; letter-spacing: 0.04em; margin-bottom: 10px; }
.category-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.category-btn {
  padding: 10px;
  border-radius: var(--radius-md);
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  font-family: inherit;
  transition: all 0.15s;
  text-align: center;
}
.category-btn:hover { border-color: var(--primary-light); color: var(--primary); background: var(--primary-surface); }
.category-btn.active { border-color: var(--primary); background: var(--primary); color: #fff; }

.intent-info { margin-top: 4px; }
.intent-badges { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 8px; }

.user-info-card {
  display: flex;
  align-items: center;
  gap: 12px;
  background: var(--surface);
  border-radius: var(--radius-md);
  padding: 14px;
}
.user-avatar-lg {
  width: 40px; height: 40px; border-radius: 50%;
  background: var(--primary-surface); color: var(--primary);
  font-size: 15px; font-weight: 700;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}
.user-detail-name { font-size: 14px; font-weight: 600; color: var(--text-primary); }
.user-detail-role { font-size: 12px; color: var(--text-tertiary); margin-top: 2px; }

.info-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 0;
  border-bottom: 1px solid var(--border);
}
.info-row:last-child { border-bottom: none; }
.info-label { font-size: 13px; color: var(--text-secondary); }
.info-value { font-size: 13px; font-weight: 500; color: var(--text-primary); }
</style>
