import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: () => import('@/views/Login.vue'),
      meta: { public: true }
    },
    {
      path: '/register',
      name: 'register',
      component: () => import('@/views/Register.vue'),
      meta: { public: true }
    },
    {
      path: '/',
      name: 'layout',
      component: () => import('@/views/Layout.vue'),
      redirect: '/home',
      children: [
        {
          path: 'home',
          name: 'home',
          component: () => import('@/views/Home.vue'),
          meta: { public: true }
        },
        {
          path: 'upload',
          name: 'upload',
          component: () => import('@/views/Upload.vue'),
          meta: { requireAuth: true }
        },
        {
          path: 'result/:taskId',
          name: 'result',
          component: () => import('@/views/Result.vue'),
          meta: { requireAuth: true }
        },
        {
          path: 'advice/:instanceId',
          name: 'advice',
          component: () => import('@/views/Advice.vue'),
          meta: { requireAuth: true }
        },
        {
          path: 'user',
          name: 'user',
          component: () => import('@/views/User.vue'),
          meta: { requireAuth: true }
        }
      ]
    },
    {
      path: '/admin',
      name: 'admin-layout',
      component: () => import('@/views/admin/Layout.vue'),
      redirect: '/admin/dashboard',
      children: [
        {
          path: 'dashboard',
          name: 'admin-dashboard',
          component: () => import('@/views/admin/Dashboard.vue')
        },
        {
          path: 'users',
          name: 'admin-users',
          component: () => import('@/views/admin/Users.vue')
        },
        {
          path: 'tasks',
          name: 'admin-tasks',
          component: () => import('@/views/admin/Tasks.vue')
        },
        {
          path: 'suggestions',
          name: 'admin-suggestions',
          component: () => import('@/views/admin/Suggestions.vue')
        },
        {
          path: 'models',
          name: 'admin-models',
          component: () => import('@/views/admin/Models.vue')
        },
        {
          path: 'settings',
          name: 'admin-settings',
          component: () => import('@/views/admin/Settings.vue')
        }
      ]
    }
  ]
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const userStore = useUserStore()

  // 如果访问的是公开页面，直接放行
  if (to.meta.public) {
    next()
    return
  }

  // 检查是否需要登录
  if (to.meta.requireAuth && !userStore.accessToken) {
    next('/login')
    return
  }

  // 检查管理员权限
  const role = userStore.userInfo?.role
  const isAdmin = role === 'admin' || role === 'superadmin' || role === 2 || role === 3
  if (to.path.startsWith('/admin') && !isAdmin) {
    next('/home')
    return
  }

  next()
})

export default router
