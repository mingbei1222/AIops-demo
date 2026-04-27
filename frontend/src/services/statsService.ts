import api, { unwrap } from './api'
import type { Statistics } from '@/types'
import * as mock from '@/mocks'

const USE_MOCK = import.meta.env.VITE_USE_MOCK === 'true'

export const statsService = {
  async get(params?: { start_date?: string; end_date?: string }): Promise<Statistics> {
    if (USE_MOCK) return mock.getStatistics()
    return unwrap(await api.get('/statistics', { params }))
  },
}
