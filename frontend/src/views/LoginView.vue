<template>
  <div style="padding:50px;text-align:center;background:white;border-radius:12px;max-width:400px;margin:100px auto;">
    <h1>D&D</h1>
    <p>Введите код</p>
    <input v-model="code" type="text" placeholder="333" style="padding:10px;font-size:18px;width:100%;margin:10px 0;" />
    <button @click="login" style="padding:10px 30px;font-size:18px;background:#4CAF50;color:white;border:none;border-radius:8px;cursor:pointer;">
      Войти
    </button>
    <p v-if="error" style="color:red;">{{ error }}</p>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const code = ref('')
const error = ref('')

console.log('LoginView loaded!')

const login = async () => {
  console.log('Login clicked, code:', code.value)
  
  try {
    const res = await fetch('/api/auth', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code: code.value })
    })
    const data = await res.json()
    console.log('Response:', data)
    
    if (res.ok) {
      if (data.role === 'admin') {
        router.push('/admin')
      } else {
        router.push('/player')
      }
    } else {
      error.value = data.detail || 'Ошибка'
    }
  } catch (e) {
    error.value = 'Ошибка соединения'
    console.error(e)
  }
}
</script>
