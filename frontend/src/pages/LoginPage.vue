<template>
  <div class="login-root">
    <!-- Left brand panel -->
    <div class="brand-panel">
      <div class="brand-content">
        <div class="brand-logo">
          <svg width="64" height="64" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
            <defs>
              <linearGradient id="logoGrad" x1="0" y1="0" x2="64" y2="64" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stop-color="rgba(255,255,255,0.22)"/>
                <stop offset="100%" stop-color="rgba(255,255,255,0.06)"/>
              </linearGradient>
              <linearGradient id="shineGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="rgba(255,255,255,0.35)"/>
                <stop offset="100%" stop-color="rgba(255,255,255,0)"/>
              </linearGradient>
            </defs>
            <!-- Base rounded square -->
            <rect x="2" y="2" width="60" height="60" rx="18" fill="url(#logoGrad)" stroke="rgba(255,255,255,0.2)" stroke-width="1.2"/>
            <!-- Top shine -->
            <rect x="2" y="2" width="60" height="26" rx="18" fill="url(#shineGrad)" opacity="0.5"/>
            <!-- PG monogram using text -->
            <text
              x="32" y="42"
              text-anchor="middle"
              font-family="'Inter', -apple-system, sans-serif"
              font-size="26"
              font-weight="700"
              letter-spacing="-1"
              fill="white"
            >PG</text>
            <!-- Small accent dot -->
            <circle cx="50" cy="52" r="2.5" fill="rgba(255,255,255,0.4)"/>
          </svg>
        </div>
        <h1 class="brand-title">PG Support</h1>
        <p class="brand-subtitle">AI 优先的智能客服系统，7×24 小时答疑解惑，让每一个问题都得到即时响应。</p>
        <div class="brand-dots">
          <span v-for="i in 9" :key="i" class="dot" :style="{ opacity: 0.08 + (i * 0.04) }" />
        </div>
      </div>
    </div>

    <!-- Right form panel -->
    <div class="form-panel">
      <div class="form-container">
        <div class="form-header">
          <h2>欢迎回来</h2>
          <p class="form-subtitle">使用您的企业账号登录</p>
        </div>

        <!-- Tab switcher -->
        <div class="tab-switcher">
          <button
            v-for="tab in tabs" :key="tab.value"
            class="tab-btn"
            :class="{ active: activeTab === tab.value }"
            @click="activeTab = tab.value"
          >{{ tab.label }}</button>
        </div>

        <!-- Login Form -->
        <form v-if="activeTab === 'login'" class="form" @submit.prevent="handleLogin">
          <div class="field">
            <label>用户名</label>
            <input
              v-model="loginForm.username"
              class="input-underline"
              placeholder="请输入用户名"
              autocomplete="username"
              required
            />
          </div>
          <div class="field">
            <label>密码</label>
            <input
              v-model="loginForm.password"
              class="input-underline"
              type="password"
              placeholder="请输入密码"
              autocomplete="current-password"
              required
            />
          </div>
          <p v-if="error" class="error-msg">{{ error }}</p>
          <button class="btn btn-primary submit-btn" type="submit" :disabled="loading">
            <span v-if="loading">登录中…</span>
            <span v-else>登录</span>
          </button>
          <p class="hint-text">演示账号：任意用户名，密码随意</p>
          <div class="demo-accounts">
            <button type="button" class="demo-btn" @click="fillDemo('employee')">员工账号</button>
            <button type="button" class="demo-btn" @click="fillDemo('agent')">坐席账号</button>
            <button type="button" class="demo-btn" @click="fillDemo('admin')">管理员账号</button>
          </div>
        </form>

        <!-- Register Form -->
        <form v-else class="form" @submit.prevent="handleRegister">
          <div class="field">
            <label>用户名</label>
            <input v-model="regForm.username" class="input-underline" placeholder="请输入用户名" required />
          </div>
          <div class="field">
            <label>密码</label>
            <input v-model="regForm.password" class="input-underline" type="password" placeholder="至少8位" required />
          </div>
          <div class="field">
            <label>角色</label>
            <div class="role-select">
              <button
                v-for="r in roles" :key="r.value"
                type="button"
                class="role-btn"
                :class="{ active: regForm.role === r.value }"
                @click="regForm.role = r.value"
              >{{ r.label }}</button>
            </div>
          </div>
          <p v-if="error" class="error-msg">{{ error }}</p>
          <button class="btn btn-primary submit-btn" type="submit" :disabled="loading">
            <span v-if="loading">注册中…</span>
            <span v-else>注册账号</span>
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { authService } from '@/services/authService'
import { roleHomeMap } from '@/router'
import { useRouter } from 'vue-router'

const auth = useAuthStore()
const router = useRouter()
const activeTab = ref<'login' | 'register'>('login')
const loading = ref(false)
const error = ref('')

const tabs = [
  { value: 'login', label: '登录' },
  { value: 'register', label: '注册' },
]

const roles = [
  { value: 'employee', label: '员工' },
  { value: 'agent', label: '坐席' },
  { value: 'admin', label: '管理员' },
]

const loginForm = ref({ username: '', password: '' })
const regForm = ref({ username: '', password: '', role: 'employee' })

const demoUsers: Record<string, { username: string; password: string }> = {
  employee: { username: '张三', password: '123456' },
  agent: { username: '李四（坐席）', password: '123456' },
  admin: { username: '管理员', password: '123456' },
}

function fillDemo(role: string) {
  const d = demoUsers[role]
  loginForm.value.username = d.username
  loginForm.value.password = d.password
}

async function handleLogin() {
  error.value = ''
  loading.value = true
  try {
    await auth.login(loginForm.value.username, loginForm.value.password)
  } catch (e: unknown) {
    error.value = e instanceof Error ? e.message : '登录失败，请重试'
  } finally {
    loading.value = false
  }
}

async function handleRegister() {
  error.value = ''
  loading.value = true
  try {
    const user = await authService.register(regForm.value.username, regForm.value.password, regForm.value.role)
    // auto-login after register
    await auth.login(regForm.value.username, regForm.value.password)
    void user
    void router
    router.push(roleHomeMap[user.role])
  } catch (e: unknown) {
    error.value = e instanceof Error ? e.message : '注册失败，请重试'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-root {
  display: flex;
  height: 100vh;
  background: var(--bg);
}

/* Left panel */
.brand-panel {
  width: 42%;
  background: linear-gradient(135deg, #1e1b4b 0%, #312e81 50%, #4338ca 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
}
.brand-content {
  padding: 48px;
  max-width: 380px;
  position: relative;
  z-index: 1;
}
.brand-logo {
  margin-bottom: 40px;
  display: flex;
  justify-content: center;
}
.brand-title {
  font-size: 38px;
  font-weight: 700;
  color: #fff;
  line-height: 1.2;
  letter-spacing: -0.04em;
  margin-bottom: 48px;
  text-align: center;
}
.brand-accent {
  color: rgba(255,255,255,0.5);
}
.brand-subtitle {
  font-size: 15px;
  color: rgba(255,255,255,0.55);
  line-height: 1.6;
}
.brand-dots {
  position: absolute;
  bottom: -40px;
  right: -20px;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
}
.dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: rgba(255,255,255,0.6);
}

/* Right panel */
.form-panel {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--surface);
}
.form-container {
  width: 100%;
  max-width: 380px;
  padding: 0 32px;
}
.form-header {
  margin-bottom: 32px;
}
.form-header h2 {
  font-size: 26px;
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: -0.02em;
  margin-bottom: 6px;
}
.form-subtitle {
  color: var(--text-secondary);
  font-size: 14px;
}

/* Tab switcher */
.tab-switcher {
  display: flex;
  border-bottom: 1px solid var(--border);
  margin-bottom: 32px;
}
.tab-btn {
  flex: 1;
  background: none;
  border: none;
  padding: 10px 0;
  font-size: 14px;
  font-weight: 500;
  color: var(--text-secondary);
  cursor: pointer;
  border-bottom: 2px solid transparent;
  margin-bottom: -1px;
  transition: all 0.15s;
  font-family: inherit;
}
.tab-btn.active {
  color: var(--primary);
  border-bottom-color: var(--primary);
}

/* Form */
.form {
  display: flex;
  flex-direction: column;
  gap: 24px;
}
.field {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.field label {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
}
.error-msg {
  color: var(--error);
  font-size: 13px;
  margin-top: -8px;
}
.submit-btn {
  width: 100%;
  padding: 13px;
  font-size: 15px;
  font-weight: 600;
  margin-top: 4px;
}
.hint-text {
  text-align: center;
  font-size: 12px;
  color: var(--text-tertiary);
  margin-top: -8px;
}
.demo-accounts {
  display: flex;
  gap: 8px;
}
.demo-btn {
  flex: 1;
  padding: 7px 10px;
  border-radius: var(--radius-pill);
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text-secondary);
  font-size: 12px;
  cursor: pointer;
  font-family: inherit;
  transition: all 0.15s;
}
.demo-btn:hover {
  background: var(--primary-surface);
  color: var(--primary);
  border-color: var(--primary-light);
}

/* Role select */
.role-select {
  display: flex;
  gap: 8px;
}
.role-btn {
  flex: 1;
  padding: 8px 12px;
  border-radius: var(--radius-pill);
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text-secondary);
  font-size: 13px;
  cursor: pointer;
  font-family: inherit;
  transition: all 0.15s;
}
.role-btn.active {
  background: var(--primary);
  color: #fff;
  border-color: var(--primary);
}

@media (max-width: 768px) {
  .brand-panel { display: none; }
  .form-panel { background: var(--bg); }
}
</style>
