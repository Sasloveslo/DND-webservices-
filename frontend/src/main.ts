import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { createRouter, createWebHistory } from 'vue-router'
import './style.css'
import App from './App.vue'

// Создаём роутер прямо здесь (для проверки)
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
      component: () => import('./views/LoginView.vue')
    },
    {
      path: '/admin',
      name: 'admin',
      component: () => import('./views/AdminView.vue')
    },
    {
      path: '/player',
      name: 'player',
      component: () => import('./views/PlayerView.vue')
    }
  ]
})

console.log('Router created!')

const app = createApp(App)
app.use(createPinia())
app.use(router)  // Регистрируем роутер
app.mount('#app')

console.log('App mounted!')
