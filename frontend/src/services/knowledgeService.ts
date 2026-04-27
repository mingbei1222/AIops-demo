import api, { unwrap } from './api'
import type { KnowledgeDocument, PageData } from '@/types'
import * as mock from '@/mocks'

const USE_MOCK = import.meta.env.VITE_USE_MOCK === 'true'

export const knowledgeService = {
  async list(params?: { page?: number; page_size?: number }): Promise<PageData<KnowledgeDocument>> {
    if (USE_MOCK) return mock.listDocuments()
    return unwrap(await api.get('/knowledge/documents', { params }))
  },

  async upload(file: File): Promise<KnowledgeDocument> {
    if (USE_MOCK) return mock.uploadDocument(file.name)
    const form = new FormData()
    form.append('file', file)
    return unwrap(await api.post('/knowledge/documents', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }))
  },

  async remove(id: number): Promise<void> {
    if (USE_MOCK) { mock.deleteDocument(id); return }
    return unwrap(await api.delete(`/knowledge/documents/${id}`))
  },

  async getStatus(id: number): Promise<KnowledgeDocument & { progress: Record<string, string> }> {
    if (USE_MOCK) return mock.getDocumentStatus(id)
    return unwrap(await api.get(`/knowledge/documents/${id}/status`))
  },
}
