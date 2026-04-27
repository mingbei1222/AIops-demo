import api, { unwrap } from './api'
import type { User, PageData, UserRole } from '@/types'
import * as mock from '@/mocks'

const USE_MOCK = import.meta.env.VITE_USE_MOCK === 'true'

export const userService = {
  async list(params?: { role?: string; page?: number; page_size?: number }): Promise<PageData<User>> {
    if (USE_MOCK) return mock.listUsers(params?.role)
    return unwrap(await api.get('/users', { params }))
  },

  async create(username: string, password: string, role: UserRole): Promise<User> {
    if (USE_MOCK) return mock.createUser(username, role)
    return unwrap(await api.post('/users', { username, password, role }))
  },

  async setStatus(id: number, isActive: boolean): Promise<{ user_id: number; is_active: boolean }> {
    if (USE_MOCK) return mock.setUserStatus(id, isActive)
    return unwrap(await api.patch(`/users/${id}/status`, { is_active: isActive }))
  },
}
