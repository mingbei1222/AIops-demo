<template>
  <div class="page-layout">
    <AdminSidebar />

    <main class="main-content">
      <div class="page-header">
        <div>
          <h1>用户管理</h1>
          <p class="page-subtitle">共 {{ total }} 个账号</p>
        </div>
        <button class="btn btn-primary" @click="showCreate = true">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
          创建用户
        </button>
      </div>

      <!-- Filter -->
      <div class="filter-bar">
        <button
          v-for="f in filters" :key="f.value"
          class="filter-btn"
          :class="{ active: roleFilter === f.value }"
          @click="setFilter(f.value)"
        >{{ f.label }}</button>
      </div>

      <!-- Table -->
      <div class="table-wrap">
        <table class="data-table">
          <thead>
            <tr>
              <th>用户</th>
              <th>角色</th>
              <th>部门</th>
              <th>状态</th>
              <th>创建时间</th>
              <th style="width:80px">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="user in users" :key="user.id">
              <td>
                <div class="user-cell">
                  <div class="avatar">{{ avatarChar(user.username) }}</div>
                  <span class="username">{{ user.username.replace('[Mock] ', '') }}</span>
                </div>
              </td>
              <td><span class="badge" :class="roleBadgeClass[user.role]">{{ roleLabel[user.role] }}</span></td>
              <td class="text-secondary">{{ user.department || '—' }}</td>
              <td>
                <div class="status-cell">
                  <span class="status-dot" :class="user.is_active ? 'active' : 'inactive'" />
                  <span class="status-text">{{ user.is_active ? '启用' : '禁用' }}</span>
                </div>
              </td>
              <td class="text-secondary">{{ user.created_at?.slice(0, 10) || '—' }}</td>
              <td>
                <label class="toggle" :title="user.is_active ? '点击禁用' : '点击启用'">
                  <input type="checkbox" :checked="user.is_active" @change="toggleStatus(user)" />
                  <span class="toggle-track" />
                </label>
              </td>
            </tr>
          </tbody>
        </table>
        <div v-if="users.length === 0" class="empty-state">暂无用户数据</div>
      </div>
    </main>

    <!-- Create modal -->
    <div v-if="showCreate" class="modal-overlay" @click.self="showCreate = false">
      <div class="modal">
        <div class="modal-header">
          <h3>创建用户</h3>
          <button class="btn-icon" @click="showCreate = false">✕</button>
        </div>
        <form class="modal-body" @submit.prevent="handleCreate">
          <div class="field">
            <label>用户名</label>
            <input v-model="form.username" class="input" placeholder="请输入用户名" required />
          </div>
          <div class="field">
            <label>密码</label>
            <input v-model="form.password" class="input" type="password" placeholder="至少8位" required />
          </div>
          <div class="field">
            <label>角色</label>
            <div class="role-btns">
              <button
                v-for="r in roles" :key="r.value"
                type="button"
                class="role-btn"
                :class="{ active: form.role === r.value }"
                @click="form.role = r.value"
              >{{ r.label }}</button>
            </div>
          </div>
          <p v-if="createError" class="error-msg">{{ createError }}</p>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="showCreate = false">取消</button>
            <button type="submit" class="btn btn-primary" :disabled="creating">
              {{ creating ? '创建中…' : '创建' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import AdminSidebar from '@/components/AdminSidebar.vue'
import { userService } from '@/services/userService'
import type { User, UserRole } from '@/types'

const users = ref<User[]>([])
const total = ref(0)
const roleFilter = ref('')
const showCreate = ref(false)
const creating = ref(false)
const createError = ref('')

const form = ref({ username: '', password: '', role: 'employee' as UserRole })

const filters = [
  { value: '', label: '全部' },
  { value: 'employee', label: '员工' },
  { value: 'agent', label: '坐席' },
  { value: 'admin', label: '管理员' },
]

const roles = [
  { value: 'employee', label: '员工' },
  { value: 'agent', label: '坐席' },
  { value: 'admin', label: '管理员' },
]

const roleLabel: Record<string, string> = { employee: '员工', agent: '坐席', admin: '管理员' }
const roleBadgeClass: Record<string, string> = { employee: 'badge-primary', agent: 'badge-purple', admin: 'badge-dark' }

onMounted(fetchUsers)

async function fetchUsers() {
  const res = await userService.list({ role: roleFilter.value || undefined })
  users.value = res.items
  total.value = res.total
}

async function setFilter(v: string) {
  roleFilter.value = v
  await fetchUsers()
}

function avatarChar(name: string) {
  return (name.replace('[Mock] ', '') || 'U')[0].toUpperCase()
}

async function toggleStatus(user: User) {
  await userService.setStatus(user.id, !user.is_active)
  user.is_active = !user.is_active
}

async function handleCreate() {
  createError.value = ''
  creating.value = true
  try {
    const u = await userService.create(form.value.username, form.value.password, form.value.role)
    users.value.push(u)
    total.value++
    showCreate.value = false
    form.value = { username: '', password: '', role: 'employee' }
  } catch (e: unknown) {
    createError.value = e instanceof Error ? e.message : '创建失败'
  } finally {
    creating.value = false
  }
}
</script>

<style scoped>
.page-layout { display: flex; height: 100vh; background: var(--bg); }
.main-content { flex: 1; padding: 36px 40px; overflow-y: auto; min-width: 0; }

.page-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  margin-bottom: 24px;
}
.page-header h1 { margin-bottom: 4px; }
.page-subtitle { color: var(--text-secondary); font-size: 14px; }

.filter-bar {
  display: flex;
  gap: 6px;
  margin-bottom: 20px;
}
.filter-btn {
  padding: 6px 16px;
  border-radius: var(--radius-pill);
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  font-family: inherit;
  transition: all 0.15s;
}
.filter-btn:hover { background: var(--surface2); }
.filter-btn.active { background: var(--primary); color: #fff; border-color: var(--primary); }

.table-wrap {
  background: var(--surface);
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}
.data-table { width: 100%; border-collapse: collapse; }
.data-table th {
  padding: 12px 16px;
  font-size: 12px;
  font-weight: 600;
  color: var(--text-tertiary);
  text-align: left;
  border-bottom: 1px solid var(--border);
  background: var(--surface2);
  text-transform: uppercase;
  letter-spacing: 0.04em;
}
.data-table td { padding: 14px 16px; border-bottom: 1px solid var(--border); font-size: 14px; }
.data-table tr:last-child td { border-bottom: none; }
.data-table tr:hover td { background: var(--surface2); }

.user-cell { display: flex; align-items: center; gap: 10px; }
.avatar {
  width: 32px; height: 32px; border-radius: 50%;
  background: var(--primary-surface); color: var(--primary);
  font-size: 13px; font-weight: 600;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}
.username { font-weight: 500; color: var(--text-primary); }
.text-secondary { color: var(--text-secondary); }

.status-cell { display: flex; align-items: center; gap: 6px; }
.status-text { font-size: 13px; color: var(--text-secondary); }

/* Toggle switch */
.toggle { position: relative; display: inline-block; cursor: pointer; }
.toggle input { opacity: 0; width: 0; height: 0; position: absolute; }
.toggle-track {
  display: block;
  width: 36px;
  height: 20px;
  border-radius: 10px;
  background: var(--border-strong);
  transition: background 0.2s;
  position: relative;
}
.toggle-track::after {
  content: '';
  position: absolute;
  top: 2px;
  left: 2px;
  width: 16px;
  height: 16px;
  border-radius: 50%;
  background: white;
  transition: transform 0.2s;
  box-shadow: 0 1px 3px rgba(0,0,0,0.2);
}
.toggle input:checked + .toggle-track { background: var(--success); }
.toggle input:checked + .toggle-track::after { transform: translateX(16px); }

.empty-state { text-align: center; padding: 60px; color: var(--text-tertiary); font-size: 14px; }

/* Modal */
.modal-overlay {
  position: fixed; inset: 0;
  background: rgba(0,0,0,0.35);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}
.modal {
  background: var(--surface);
  border-radius: var(--radius-lg);
  width: 400px;
  box-shadow: var(--shadow-lg);
  overflow: hidden;
}
.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 24px;
  border-bottom: 1px solid var(--border);
}
.modal-header h3 { font-size: 16px; }
.modal-body { padding: 24px; display: flex; flex-direction: column; gap: 20px; }
.field { display: flex; flex-direction: column; gap: 8px; }
.field label { font-size: 13px; font-weight: 500; color: var(--text-secondary); }
.role-btns { display: flex; gap: 8px; }
.role-btn {
  flex: 1;
  padding: 8px;
  border-radius: var(--radius-pill);
  border: 1px solid var(--border);
  background: var(--surface);
  font-size: 13px;
  cursor: pointer;
  font-family: inherit;
  color: var(--text-secondary);
  transition: all 0.15s;
}
.role-btn.active { background: var(--primary); color: #fff; border-color: var(--primary); }
.error-msg { color: var(--error); font-size: 13px; }
.modal-footer { display: flex; gap: 8px; justify-content: flex-end; }
</style>
