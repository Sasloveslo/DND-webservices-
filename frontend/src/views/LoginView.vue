<template>
  <div class="login-container">
    <h1>D&D Interactive Map</h1>
    <p>Введите код доступа к комнате</p>
    <input 
      v-model="code" 
      type="text" 
      placeholder="Например: 333"
      @keyup.enter="handleLogin"
    />
    <button @click="handleLogin" :disabled="isLoading">
      {{ isLoading ? 'Загрузка...' : 'Войти' }}
    </button>
    <p v-if="error" class="error">{{ error }}</p>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useGameStore } from '../stores/game'

const router = useRouter()
const gameStore = useGameStore()
const code = ref('')
const isLoading = ref(false)
const error = ref('')

const handleLogin = async () => {
  if (!code.value.trim()) {
    error.value = 'Введите код'
    return
  }

  isLoading.value = true
  error.value = ''

  try {
    const response = await fetch('/api/auth', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code: code.value.trim() })
    })

    const data = await response.json()

    if (!response.ok) {
      error.value = data.detail || 'Ошибка авторизации'
      return
    }

    console.log('🔐 Login response:', JSON.stringify(data, null, 2))
    console.log('🔐 Room ID from response:', data.room_id)
    
    // Сохраняем в localStorage
    localStorage.setItem('token', data.token)
    localStorage.setItem('role', data.role)
    localStorage.setItem('roomId', data.room_id)
    
    // Сохраняем в store
    gameStore.roomId = data.room_id
    
    // Проверяем, что сохранилось
    console.log('🔐 localStorage roomId:', localStorage.getItem('roomId'))
    console.log('🔐 store roomId:', gameStore.roomId)
    console.log('🔐 Role:', data.role)

    // Перенаправляем
    if (data.role === 'admin') {
      await router.push('/admin')
    } else {
      await router.push('/player')
    }
  } catch (err) {
    console.error('Login error:', err)
    error.value = 'Ошибка соединения с сервером'
  } finally {
    isLoading.value = false
  }
}
</script>

<style scoped>
.login-container {
  max-width: 400px;
  margin: 100px auto;
  text-align: center;
  padding: 40px;
  border-radius: 12px;
  background: #1a1a2e;
  border: 1px solid #2a2a4e;
}

.login-container h1 {
  color: #e0e0e0;
  margin-bottom: 8px;
}

.login-container p {
  color: #666;
  margin-bottom: 20px;
}

input {
  width: 100%;
  padding: 12px;
  font-size: 18px;
  border: 2px solid #2a2a4e;
  border-radius: 8px;
  margin: 16px 0;
  text-align: center;
  background: #0a0a1a;
  color: #e0e0e0;
}

input:focus {
  outline: none;
  border-color: #4caf50;
}

button {
  width: 100%;
  padding: 12px;
  font-size: 18px;
  background: #4caf50;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: opacity 0.2s;
}

button:disabled {
  background: #2a2a4e;
  cursor: not-allowed;
}

.error {
  color: #ef5350;
  margin-top: 12px;
}
</style>
