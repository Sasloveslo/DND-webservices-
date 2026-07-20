import { createRouter, createWebHistory } from 'vue-router'

console.log('Router loading...')

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      redirect: '/login'
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/LoginView.vue')
    },
    {
      path: '/admin',
      name: 'admin',
      component: () => import('../views/AdminView.vue')
    },
    {
      path: '/player',
      name: 'player',
      component: () => import('../views/PlayerView.vue')
    }
  ]
})

console.log('Router created!')
export default router
