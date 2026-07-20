<template>
  <div>
    <h1>Игровая карта</h1>
    <p>Здесь будет отображение гексов и фишек</p>
    <button @click="logout">Выйти</button>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'

const router = useRouter()

const logout = () => {
  localStorage.clear()
  router.push('/login')
}
</script>
