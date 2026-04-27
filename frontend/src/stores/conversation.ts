import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Conversation, Message, ConversationDetail } from '@/types'
import { conversationService } from '@/services/conversationService'

export const useConversationStore = defineStore('conversation', () => {
  const list = ref<Conversation[]>([])
  const activeId = ref<number | null>(null)
  const messages = ref<Message[]>([])
  const activeConv = ref<Conversation | null>(null)
  const loading = ref(false)
  const aiStreaming = ref(false)

  async function fetchList(q?: string) {
    const res = await conversationService.list({ q })
    list.value = res.items
  }

  async function selectConversation(id: number) {
    activeId.value = id
    loading.value = true
    try {
      const detail: ConversationDetail = await conversationService.getMessages(id)
      activeConv.value = detail.conversation as Conversation
      messages.value = detail.messages
    } finally {
      loading.value = false
    }
  }

  async function newConversation() {
    const c = await conversationService.create()
    list.value.unshift(c)
    await selectConversation(c.id)
    return c
  }

  async function deleteConversation(id: number) {
    await conversationService.remove(id)
    list.value = list.value.filter(c => c.id !== id)
    if (activeId.value === id) {
      activeId.value = null
      activeConv.value = null
      messages.value = []
    }
  }

  async function closeConversation() {
    if (!activeId.value) return
    await conversationService.close(activeId.value)
    if (activeConv.value) activeConv.value.status = 'closed'
    const c = list.value.find(c => c.id === activeId.value)
    if (c) c.status = 'closed'
  }

  async function transferToAgent() {
    if (!activeId.value) return
    const res = await conversationService.transfer(activeId.value)
    if (activeConv.value) {
      activeConv.value.status = 'transferred'
      activeConv.value.ticket_id = res.ticket_id
      activeConv.value.ticket_status = 'pending'
    }
    const c = list.value.find(c => c.id === activeId.value)
    if (c) { c.status = 'transferred'; c.ticket_id = res.ticket_id; c.ticket_status = 'pending' }
  }

  async function sendMessage(content: string) {
    if (!activeId.value) return
    const userMsg: Message = {
      id: Date.now(),
      role: 'user',
      content,
      sources: null,
      created_at: new Date().toISOString(),
    }
    messages.value.push(userMsg)

    const aiMsg: Message = {
      id: Date.now() + 1,
      role: 'assistant',
      content: '',
      sources: null,
      created_at: new Date().toISOString(),
    }
    messages.value.push(aiMsg)
    aiStreaming.value = true

    const USE_MOCK = import.meta.env.VITE_USE_MOCK === 'true'
    if (USE_MOCK) {
      const replies = [
        '感谢您的提问。根据我们的知识库，这个问题的解决步骤如下：\n\n1. 首先检查相关配置是否正确\n2. 确认服务运行状态\n3. 查看系统日志定位具体错误\n\n如果以上步骤无法解决，可以尝试重启相关服务。',
        '您好，关于这个问题，我找到了相关解决方案。\n\n通常情况下，这类问题是由配置不当引起的。建议您：\n- 核查当前配置\n- 参考官方文档\n- 如问题持续，请转人工处理。',
        '请问您能提供更多关于这个问题的详细信息吗？\n\n比如：\n- 具体的错误提示\n- 问题出现的时间\n- 之前是否正常使用过\n\n这样可以帮助我更准确地为您提供解决方案。',
      ]
      const text = replies[Math.floor(Math.random() * replies.length)]
      for (let i = 0; i < text.length; i++) {
        await new Promise(r => setTimeout(r, 18))
        aiMsg.content += text[i]
        // trigger reactivity
        messages.value = [...messages.value]
      }
      aiMsg.sources = [{ chunk_id: 1, heading_path: '[Mock] 知识库/相关文档', content: '[Mock] 相关知识片段...' }]
      messages.value = [...messages.value]
      aiStreaming.value = false
    } else {
      try {
        const response = await conversationService.streamMessage(activeId.value, content)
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
            if (json.done) {
              aiMsg.sources = json.sources || null
            } else {
              aiMsg.content += json.delta
            }
            messages.value = [...messages.value]
          }
        }
      } finally {
        aiStreaming.value = false
      }
    }
  }

  return {
    list, activeId, messages, activeConv, loading, aiStreaming,
    fetchList, selectConversation, newConversation, deleteConversation,
    closeConversation, transferToAgent, sendMessage,
  }
})
