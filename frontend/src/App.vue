<template>
  <div id="app">
    <router-view />
  </div>
</template>

<script setup lang="ts">
console.log('App.vue loaded!')
</script>

<style>
#app {
  padding: 20px;
  background: #f0f0f0;
  min-height: 100vh;
}
h1 {
  color: #4CAF50;
}
</style>
