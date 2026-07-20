<template>
  <div class="admin-panel">
    <header class="admin-header">
      <h1>Админ-панель</h1>
      <div class="header-actions">
        <button @click="saveMap" class="btn btn-success">Сохранить карту</button>
        <button @click="loadMap" class="btn btn-info">Загрузить карту</button>
        <button @click="resetGame" class="btn btn-warning">Сбросить игру</button>
        <button @click="logout" class="btn btn-danger">Выйти</button>
      </div>
    </header>

    <div class="admin-grid">
      <!-- Левая колонка: Редактор карты -->
      <div class="card map-editor">
        <h3>Редактор карты</h3>
        <p>Кликните по гексу, чтобы изменить текстуру</p>
        <div class="texture-palette">
          <div 
            v-for="texture in textures" 
            :key="texture"
            class="texture-item"
            :class="{ active: selectedTexture === texture }"
            @click="selectedTexture = texture"
          >
            <div class="texture-preview" :style="{ background: textureColors[texture] }"></div>
            <span>{{ texture }}</span>
          </div>
        </div>
        <div class="map-container">
          <canvas ref="mapCanvas" class="map-canvas"></canvas>
        </div>
      </div>

      <!-- Правая колонка: Управление игрой -->
      <div class="card game-controls">
        <h3>Управление игрой</h3>
        
        <div class="players-section">
          <h4>Игроки</h4>
          <div class="player-list">
            <div v-for="(player, index) in players" :key="index" class="player-item">
              <span>{{ player.name }}</span>
              <div class="hp-control">
                <button @click="adjustHP(player, -5)" class="btn btn-sm btn-danger">-5</button>
                <span class="hp-value">{{ player.hp }}</span>
                <button @click="adjustHP(player, 5)" class="btn btn-sm btn-success">+5</button>
              </div>
            </div>
          </div>
          <button @click="addPlayer" class="btn btn-primary">Добавить игрока</button>
        </div>

        <div class="music-section">
          <h4>Музыка</h4>
          <input v-model="musicUrl" placeholder="URL музыкального файла" class="input-field" />
          <button @click="updateMusic" class="btn btn-info">Обновить музыку</button>
        </div>

        <div class="game-status">
          <h4>Статус игры</h4>
          <p>Комната: {{ roomId }}</p>
          <p>Игроков: {{ players.length }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useGameStore } from '../stores/game'
import { useSocketStore } from '../stores/socket'

const router = useRouter()
const gameStore = useGameStore()
const socketStore = useSocketStore()

// Состояние
const roomId = ref(localStorage.getItem('roomId') || '')
const selectedTexture = ref('grass')
const musicUrl = ref('')
const players = ref([
  { id: 1, name: 'Воин', hp: 10 },
  { id: 2, name: 'Маг', hp: 8 },
  { id: 3, name: 'Лучник', hp: 6 }
])

// Доступные текстуры
const textures = ['grass', 'stone', 'water', 'forest', 'mountain', 'sand', 'snow', 'lava']
const textureColors: Record<string, string> = {
  grass: '#7cb342',
  stone: '#9e9e9e',
  water: '#42a5f5',
  forest: '#2e7d32',
  mountain: '#795548',
  sand: '#fdd835',
  snow: '#ffffff',
  lava: '#ef5350'
}

// Canvas
const mapCanvas = ref<HTMLCanvasElement | null>(null)

// Функции
const logout = () => {
  localStorage.clear()
  router.push('/login')
}

const addPlayer = () => {
  const name = prompt('Введите имя игрока:')
  if (name) {
    players.value.push({ id: Date.now(), name, hp: 10 })
  }
}

const adjustHP = (player: any, amount: number) => {
  player.hp = Math.max(0, player.hp + amount)
  // Отправляем на сервер
  socketStore.socket?.emit('update_hp', {
    player_id: player.id,
    hp_value: player.hp
  })
}

const saveMap = () => {
  alert('Функция сохранения карты будет здесь')
  // TODO: сохранить карту
}

const loadMap = () => {
  alert('Функция загрузки карты будет здесь')
  // TODO: загрузить карту
}

const resetGame = () => {
  if (confirm('Сбросить игру? Все данные будут удалены!')) {
    // TODO: сбросить игру
    alert('Игра сброшена')
  }
}

const updateMusic = () => {
  if (musicUrl.value) {
    socketStore.socket?.emit('update_music', {
      url: musicUrl.value
    })
    alert('Музыка обновлена')
  }
}

// Инициализация
onMounted(() => {
  // Подключаем сокет
  if (roomId.value) {
    socketStore.connect(roomId.value)
  }
  
  // Рисуем карту на Canvas
  const canvas = mapCanvas.value
  if (canvas) {
    const ctx = canvas.getContext('2d')!
    // TODO: отрисовка гексов
    ctx.fillStyle = '#e0e0e0'
    ctx.fillRect(0, 0, canvas.width, canvas.height)
    ctx.fillStyle = '#333'
    ctx.font = '20px Arial'
    ctx.textAlign = 'center'
    ctx.fillText('Здесь будет карта', canvas.width/2, canvas.height/2)
  }
})
</script>

<style scoped>
.admin-panel {
  min-height: 100vh;
  background: #f5f5f5;
}

.admin-header {
  background: #2c3e50;
  color: white;
  padding: 20px 40px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.admin-grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 20px;
  padding: 20px 40px;
}

.card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.card h3 {
  margin-top: 0;
  color: #2c3e50;
}

.texture-palette {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin: 16px 0;
}

.texture-item {
  cursor: pointer;
  padding: 6px 10px;
  border-radius: 6px;
  border: 2px solid transparent;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: all 0.2s;
}

.texture-item:hover {
  background: #f0f0f0;
}

.texture-item.active {
  border-color: #2196f3;
  background: #e3f2fd;
}

.texture-preview {
  width: 24px;
  height: 24px;
  border-radius: 4px;
  border: 1px solid #ddd;
}

.map-container {
  width: 100%;
  height: 400px;
  background: #e0e0e0;
  border-radius: 8px;
  overflow: hidden;
}

.map-canvas {
  width: 100%;
  height: 100%;
}

.player-list {
  margin: 10px 0;
}

.player-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: #f8f9fa;
  border-radius: 6px;
  margin-bottom: 6px;
}

.hp-control {
  display: flex;
  align-items: center;
  gap: 8px;
}

.hp-value {
  font-weight: bold;
  min-width: 30px;
  text-align: center;
}

.btn {
  padding: 8px 16px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s;
}

.btn:hover {
  opacity: 0.8;
}

.btn-sm {
  padding: 4px 8px;
  font-size: 12px;
}

.btn-primary { background: #2196f3; color: white; }
.btn-success { background: #4caf50; color: white; }
.btn-danger { background: #f44336; color: white; }
.btn-warning { background: #ff9800; color: white; }
.btn-info { background: #00bcd4; color: white; }

.input-field {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  margin: 8px 0;
}

.music-section {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #eee;
}

.game-status {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #eee;
}

.players-section {
  margin-bottom: 10px;
}

h4 {
  margin: 10px 0;
  color: #555;
}
</style>
