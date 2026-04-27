import api, { unwrap } from './api'
import type { Ticket, TicketDetail, PageData, TicketCategory, Message } from '@/types'
import * as mock from '@/mocks'

const USE_MOCK = import.meta.env.VITE_USE_MOCK === 'true'

export const ticketService = {
  async list(params?: { status?: string; page?: number; page_size?: number }): Promise<PageData<Ticket>> {
    if (USE_MOCK) return mock.listTickets(params?.status)
    return unwrap(await api.get('/tickets', { params }))
  },

  async get(id: number): Promise<TicketDetail> {
    if (USE_MOCK) return mock.getTicketDetail(id)
    return unwrap(await api.get(`/tickets/${id}`))
  },

  async accept(id: number): Promise<{ ticket_id: number; status: string; agent_id: number }> {
    if (USE_MOCK) return mock.acceptTicket(id)
    return unwrap(await api.post(`/tickets/${id}/accept`))
  },

  async close(id: number): Promise<{ ticket_id: number; status: string; closed_at: string }> {
    if (USE_MOCK) return mock.closeTicket(id)
    return unwrap(await api.post(`/tickets/${id}/close`))
  },

  async sendMessage(id: number, content: string): Promise<Message> {
    if (USE_MOCK) return mock.sendAgentMessage(id, content)
    return unwrap(await api.post(`/tickets/${id}/messages`, { content }))
  },

  async setCategory(id: number, category: TicketCategory): Promise<{ ticket_id: number; category: TicketCategory }> {
    if (USE_MOCK) return mock.setTicketCategory(id, category)
    return unwrap(await api.patch(`/tickets/${id}/category`, { category }))
  },

  /** Returns a fetch Response for AI-assist SSE stream */
  streamAiAssist(id: number): Promise<Response> {
    const token = localStorage.getItem('token') || ''
    return fetch(`${import.meta.env.VITE_API_BASE_URL || '/api'}/tickets/${id}/ai-assist`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${token}` },
    })
  },
}
