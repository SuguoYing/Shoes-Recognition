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
        },
        {
          path: 'community',
          name: 'community',
          component: () => import('@/views/Community.vue'),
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

router.beforeEach((to, from) => {
  const userStore = useUserStore()

  if (to.meta.public) {
    return
  }

  if (to.meta.requireAuth && !userStore.accessToken) {
    return '/login'
  }

  const role = userStore.userInfo?.role
  const isAdmin = role >= 2
  if (to.path.startsWith('/admin') && !isAdmin) {
    return '/home'
  }
})

export default router
