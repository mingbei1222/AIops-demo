import api, { unwrap } from './api'
import type { LoginResponse, User } from '@/types'
import * as mock from '@/mocks'

const USE_MOCK = import.meta.env.VITE_USE_MOCK === 'true'

export const authService = {
  async login(username: string, password: string): Promise<LoginResponse> {
    if (USE_MOCK) return mock.loginUser(username, password)
    return unwrap(await api.post('/auth/login', { username, password }))
  },

  async register(username: string, password: string, role: string): Promise<User> {
    if (USE_MOCK) return mock.registerUser(username, password, role)
    return unwrap(await api.post('/auth/register', { username, password, role }))
  },

  async getMe(): Promise<User> {
    if (USE_MOCK) return mock.getCurrentUser()
    return unwrap(await api.get('/auth/me'))
  },
}
