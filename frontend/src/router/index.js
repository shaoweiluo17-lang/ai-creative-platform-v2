import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/login', component: () => import('@/views/LoginView.vue') },
  { path: '/', redirect: '/monitor' },
  { path: '/monitor', component: () => import('@/views/MonitorView.vue'), meta: { requiresAuth: true } },
  { path: '/novels', component: () => import('@/views/NovelListView.vue'), meta: { requiresAuth: true } },
  { path: '/novels/:id', component: () => import('@/views/NovelDetailView.vue'), meta: { requiresAuth: true } },
  { path: '/sync-tasks', component: () => import('@/views/SyncTaskView.vue'), meta: { requiresAuth: true } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, _from, next) => {
  const token = localStorage.getItem('token')
  if (to.meta.requiresAuth && !token) {
    next('/login')
  } else if (to.path === '/login' && token) {
    next('/')
  } else {
    next()
  }
})

export default router
