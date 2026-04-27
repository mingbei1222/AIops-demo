import api, { unwrap } from './api'
import type { Conversation, ConversationDetail, PageData } from '@/types'
import * as mock from '@/mocks'

const USE_MOCK = import.meta.env.VITE_USE_MOCK === 'true'

export const conversationService = {
  async list(params?: { page?: number; page_size?: number; q?: string }): Promise<PageData<Conversation>> {
    if (USE_MOCK) return mock.listConversations(params?.q)
    return unwrap(await api.get('/conversations', { params }))
  },

  async create(): Promise<Conversation> {
    if (USE_MOCK) return mock.createConversation()
    return unwrap(await api.post('/conversations'))
  },

  async remove(id: number): Promise<void> {
    if (USE_MOCK) { mock.deleteConversation(id); return }
    return unwrap(await api.delete(`/conversations/${id}`))
  },

  async getMessages(id: number): Promise<ConversationDetail> {
    if (USE_MOCK) return mock.getConversationDetail(id)
    return unwrap(await api.get(`/conversations/${id}/messages`))
  },

  async close(id: number): Promise<{ status: string }> {
    if (USE_MOCK) { mock.closeConversation(id); return { status: 'closed' } }
    return unwrap(await api.post(`/conversations/${id}/close`))
  },

  async transfer(id: number): Promise<{ ticket_id: number; ticket_status: string; conversation_status: string }> {
    if (USE_MOCK) return mock.transferConversation(id)
    return unwrap(await api.post(`/conversations/${id}/transfer`))
  },

  /** Returns an EventSource for streaming AI reply */
  streamMessage(conversationId: number, content: string): Promise<Response> {
    const token = localStorage.getItem('token') || ''
    return fetch(`${import.meta.env.VITE_API_BASE_URL || '/api'}/conversations/${conversationId}/messages`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ content }),
    })
  },
}
