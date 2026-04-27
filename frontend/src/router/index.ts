import { createRouter, createWebHistory } from 'vue-router'
import type { UserRole } from '@/types'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/login' },
    {
      path: '/login',
      name: 'Login',
      component: () => import('@/pages/LoginPage.vue'),
      meta: { requiresAuth: false },
    },
    {
      path: '/employee',
      name: 'Employee',
      component: () => import('@/pages/EmployeePage.vue'),
      meta: { requiresAuth: true, role: 'employee' },
    },
    {
      path: '/agent',
      name: 'Agent',
      component: () => import('@/pages/AgentPage.vue'),
      meta: { requiresAuth: true, role: 'agent' },
    },
    {
      path: '/admin/knowledge',
      name: 'Knowledge',
      component: () => import('@/pages/KnowledgePage.vue'),
      meta: { requiresAuth: true, role: 'admin' },
    },
    {
      path: '/admin/users',
      name: 'Users',
      component: () => import('@/pages/UserManagePage.vue'),
      meta: { requiresAuth: true, role: 'admin' },
    },
    {
      path: '/admin/statistics',
      name: 'Statistics',
      component: () => import('@/pages/StatisticsPage.vue'),
      meta: { requiresAuth: true, role: 'admin' },
    },
    { path: '/:pathMatch(.*)*', redirect: '/login' },
  ],
})

const roleHomeMap: Record<UserRole, string> = {
  employee: '/employee',
  agent: '/agent',
  admin: '/admin/knowledge',
}

router.beforeEach((to, _from, next) => {
  const token = localStorage.getItem('token')
  const userStr = localStorage.getItem('user')
  const user = userStr ? JSON.parse(userStr) : null

  if (to.meta.requiresAuth && !token) {
    return next('/login')
  }

  if (token && user && to.path === '/login') {
    return next(roleHomeMap[user.role as UserRole] || '/login')
  }

  if (to.meta.requiresAuth && to.meta.role && user?.role !== to.meta.role) {
    return next(roleHomeMap[user?.role as UserRole] || '/login')
  }

  next()
})

export default router
export { roleHomeMap }
