import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Ticket, Message, TicketCategory } from '@/types'
import { ticketService } from '@/services/ticketService'

export const useTicketStore = defineStore('ticket', () => {
  const pendingList = ref<Ticket[]>([])
  const processingList = ref<Ticket[]>([])
  const closedList = ref<Ticket[]>([])
  const activeTicket = ref<Ticket | null>(null)
  const messages = ref<Message[]>([])
  const aiSuggestion = ref('')
  const aiStreaming = ref(false)
  const loading = ref(false)

  async function fetchAll() {
    const [p, pr, c] = await Promise.all([
      ticketService.list({ status: 'pending' }),
      ticketService.list({ status: 'processing' }),
      ticketService.list({ status: 'closed' }),
    ])
    pendingList.value = p.items
    processingList.value = pr.items
    closedList.value = c.items
  }

  async function selectTicket(id: number) {
    loading.value = true
    try {
      const detail = await ticketService.get(id)
      activeTicket.value = detail.ticket
      messages.value = detail.messages
    } finally {
      loading.value = false
    }
  }

  async function accept(id: number) {
    await ticketService.accept(id)
    const t = [...pendingList.value, ...processingList.value, ...closedList.value].find(t => t.id === id)
    if (t) {
      t.status = 'processing'
      t.agent_id = 2
      pendingList.value = pendingList.value.filter(x => x.id !== id)
      processingList.value.unshift(t)
    }
    if (activeTicket.value?.id === id) activeTicket.value.status = 'processing'
  }

  async function close(id: number) {
    await ticketService.close(id)
    const t = processingList.value.find(t => t.id === id)
    if (t) {
      t.status = 'closed'
      processingList.value = processingList.value.filter(x => x.id !== id)
      closedList.value.unshift(t)
    }
    if (activeTicket.value?.id === id) activeTicket.value.status = 'closed'
  }

  async function sendMessage(content: string) {
    if (!activeTicket.value) return
    const msg = await ticketService.sendMessage(activeTicket.value.id, content)
    messages.value.push(msg)
  }

  async function setCategory(category: TicketCategory) {
    if (!activeTicket.value) return
    await ticketService.setCategory(activeTicket.value.id, category)
    activeTicket.value.category = category
  }

  async function fetchAiAssist() {
    if (!activeTicket.value) return
    aiSuggestion.value = ''
    aiStreaming.value = true

    const USE_MOCK = import.meta.env.VITE_USE_MOCK === 'true'
    if (USE_MOCK) {
      const text = '[Mock] 建议回复：\n\n您好，感谢您联系IT支持。\n\n根据您描述的情况，我建议按以下步骤操作：\n1. 先执行标准排查步骤\n2. 如问题依然存在，请提供截图\n3. 我们将在1个工作日内跟进处理\n\n如有其他问题，随时联系我们。'
      for (const char of text) {
        await new Promise(r => setTimeout(r, 15))
        aiSuggestion.value += char
      }
      aiStreaming.value = false
    } else {
      try {
        const response = await ticketService.streamAiAssist(activeTicket.value.id)
        const reader = response.body!.getReader()
        const decoder = new TextDecoder()
        let buffer = ''
        while (true) {
          const { done, value } = await reader.read()
          if (done) break
          buffer += decoder.decode(value, { stream: true })
          const lines = buffer.split('\n')
          buffer = lines.pop() || ''
          for (const line of lines) {
            if (!line.startsWith('data: ')) continue
            const json = JSON.parse(line.slice(6))
            if (!json.done) aiSuggestion.value += json.delta
          }
        }
      } finally {
        aiStreaming.value = false
      }
    }
  }

  return {
    pendingList, processingList, closedList, activeTicket, messages,
    aiSuggestion, aiStreaming, loading,
    fetchAll, selectTicket, accept, close, sendMessage, setCategory, fetchAiAssist,
  }
})
