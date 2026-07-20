<template>
  <div class="admin-panel">
    <header class="admin-header">
      <h1>Админ-панель</h1>
      <div class="header-actions">
        <button @click="showSaveModal = true" class="btn btn-success">Сохранить карту</button>
        <button @click="loadMapFromDB" class="btn btn-info">Загрузить карту</button>
        <button @click="resetMap" class="btn btn-warning">Очистить</button>
        <button @click="logout" class="btn btn-danger">Выйти</button>
      </div>
    </header>

    <div class="admin-grid">
      <div class="card map-editor">
        <h3>Редактор карты</h3>
        
        <div class="room-select">
          <label>Номер комнаты для сохранения:</label>
          <div class="room-input-group">
            <input 
              v-model.number="roomNumber" 
              type="number" 
              min="1" 
              placeholder="Например: 1"
              class="input-field"
            />
            <button @click="setRoom" class="btn btn-primary">Переключить комнату</button>
          </div>
          <div class="room-info" v-if="currentRoomId">
            Текущая комната: <strong>{{ currentRoomId }}</strong>
          </div>
        </div>

        <div class="map-info">
          <span v-if="gameStore.mapName">{{ gameStore.mapName }}</span>
          <span>Гексов: {{ Object.keys(gameStore.mapData).length }}</span>
          <span>Игроков: {{ gameStore.players.length }}</span>
        </div>
        
        <div class="texture-palette">
          <div 
            v-for="texture in textures" 
            :key="texture.name"
            class="texture-item"
            :class="{ active: selectedTexture === texture.name }"
            @click="selectedTexture = texture.name"
          >
            <div class="texture-preview" :style="{ background: texture.color }"></div>
            <span>{{ texture.name }}</span>
          </div>
        </div>

        <div class="map-container">
          <HexGrid 
            ref="hexGridRef"
            :editable="true"
            :selected-texture="selectedTexture"
            @hex-click="onHexClick"
          />
        </div>
      </div>

      <div class="card game-controls">
        <h3>Управление игроками</h3>
        
        <div class="players-section">
          <h4>Игроки</h4>
          <div class="player-actions">
            <input v-model="newPlayerName" placeholder="Имя игрока" class="input-field" @keyup.enter="addPlayer" />
            <button @click="addPlayer" class="btn btn-primary">Добавить</button>
          </div>
          
          <div class="player-list">
            <div v-for="player in gameStore.players" :key="player.id" class="player-item">
              <div class="player-info">
                <span class="player-color" :style="{ background: player.color }"></span>
                <span class="player-name">{{ player.name }}</span>
                <span class="player-pos">({{ player.q }}, {{ player.r }})</span>
              </div>
              <div class="player-controls">
                <div class="hp-control">
                  <button @click="adjustHP(player, -5)" class="btn btn-sm btn-danger">-5</button>
                  <span class="hp-value">{{ player.hp }}/{{ player.maxHp }}</span>
                  <button @click="adjustHP(player, 5)" class="btn btn-sm btn-success">+5</button>
                </div>
                <button @click="removePlayer(player.id)" class="btn btn-sm btn-danger">✕</button>
              </div>
            </div>
            <div v-if="gameStore.players.length === 0" class="empty-message">
              Нет игроков
            </div>
          </div>
        </div>

        <div class="music-section">
          <h4>Музыка</h4>
          <input v-model="musicUrl" placeholder="URL музыкального файла" class="input-field" />
          <button @click="updateMusic" class="btn btn-info">▶Обновить</button>
          <div v-if="currentMusic" class="current-music">
            {{ currentMusic }}
          </div>
        </div>

        <div class="game-status">
          <h4>Статус</h4>
          <p><strong>Комната:</strong> {{ currentRoomId || gameStore.roomId }}</p>
          <p><strong>Игроков:</strong> {{ gameStore.players.length }}</p>
          <p><strong>Гексов:</strong> {{ Object.keys(gameStore.mapData).length }}</p>
          <p><strong>Socket:</strong> {{ socketStore.isConnected ? '🟢 Подключен' : '🔴 Отключен' }}</p>
        </div>
      </div>
    </div>

    <!-- Модальное окно сохранения -->
    <div v-if="showSaveModal" class="modal-overlay" @click.self="showSaveModal = false">
      <div class="modal">
        <h2>Сохранить карту</h2>
        <p>Комната: <strong>{{ currentRoomId }}</strong></p>
        <input v-model="mapName" placeholder="Введите название карты" class="input-field" @keyup.enter="confirmSave" />
        <div class="modal-actions">
          <button @click="confirmSave" class="btn btn-success">Сохранить</button>
          <button @click="showSaveModal = false" class="btn btn-danger">Отмена</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useGameStore } from '../stores/game'
import { useSocketStore } from '../stores/socket'
import HexGrid from '../components/HexGrid.vue'

const router = useRouter()
const gameStore = useGameStore()
const socketStore = useSocketStore()

const selectedTexture = ref('grass')
const musicUrl = ref('')
const currentMusic = ref('')
const newPlayerName = ref('')
const mapName = ref('')
const showSaveModal = ref(false)
const roomNumber = ref(1)
const currentRoomId = ref('')
const hexGridRef = ref<InstanceType<typeof HexGrid> | null>(null)

const textures = [
  { name: 'grass', color: '#7cb342' },
  { name: 'stone', color: '#9e9e9e' },
  { name: 'water', color: '#42a5f5' },
  { name: 'forest', color: '#2e7d32' },
  { name: 'mountain', color: '#795548' },
  { name: 'sand', color: '#fdd835' },
  { name: 'snow', color: '#e8e8e8' },
  { name: 'lava', color: '#ef5350' }
]

// Переключение комнаты
const setRoom = async () => {
  if (!roomNumber.value || roomNumber.value < 1) {
    alert('Введите номер комнаты (число >= 1)')
    return
  }
  const newRoomId = `game_${roomNumber.value}`
  currentRoomId.value = newRoomId
  
  // Загружаем карту из этой комнаты
  await gameStore.loadMapFromDB(newRoomId)
  await gameStore.loadPlayersFromDB(newRoomId)
  hexGridRef.value?.renderGrid(gameStore.mapData)
  
  console.log('Переключено на комнату:', newRoomId)
}

const onHexClick = (q: number, r: number) => {
  if (selectedTexture.value) {
    gameStore.updateMapHex(q, r, selectedTexture.value)
  }
}

const addPlayer = async () => {
  const name = newPlayerName.value.trim()
  if (!name) {
    alert('Введите имя игрока')
    return
  }
  
  const q = Math.floor(Math.random() * 5) - 2
  const r = Math.floor(Math.random() * 5) - 2
  gameStore.addPlayer(name, q, r)
  await gameStore.savePlayersToDB()
  newPlayerName.value = ''
}

const removePlayer = async (id: string | number) => {
  if (confirm('Удалить игрока?')) {
    gameStore.removePlayer(id)
    await gameStore.savePlayersToDB()
  }
}

const adjustHP = async (player: any, amount: number) => {
  const newHp = Math.max(0, player.hp + amount)
  gameStore.updatePlayerHP(player.id, newHp)
  await gameStore.savePlayersToDB()
}

const confirmSave = async () => {
  const name = mapName.value.trim()
  if (!name) {
    alert('Введите название карты')
    return
  }
  
  // Сохраняем в текущую комнату
  const roomToSave = currentRoomId.value || `game_${roomNumber.value}`
  gameStore.roomId = roomToSave
  
  console.log('💾 Сохранение в комнату:', roomToSave)
  
  const success = await gameStore.saveMapToDB(name)
  if (success) {
    await gameStore.savePlayersToDB()
    alert(`✅ Карта "${name}" сохранена в комнату ${roomToSave}!`)
    showSaveModal.value = false
    mapName.value = ''
  } else {
    alert('❌ Ошибка сохранения карты')
  }
}

const loadMapFromDB = async () => {
  const roomId = currentRoomId.value || `game_${roomNumber.value}`
  const success = await gameStore.loadFullState(roomId)
  if (success) {
    hexGridRef.value?.renderGrid(gameStore.mapData)
    alert('✅ Карта загружена из БД!')
  } else {
    alert('❌ Карта не найдена в БД')
  }
}

const resetMap = () => {
  if (confirm('Очистить карту?')) {
    gameStore.setMapData({})
    gameStore.setPlayers([])
    hexGridRef.value?.renderGrid({})
  }
}

const updateMusic = async () => {
  if (musicUrl.value) {
    currentMusic.value = musicUrl.value
    const roomId = currentRoomId.value || `game_${roomNumber.value}`
    gameStore.roomId = roomId
    await gameStore.updateMusicInDB(musicUrl.value)
    alert('🎵 Музыка обновлена!')
  }
}

const logout = () => {
  localStorage.clear()
  socketStore.disconnect()
  router.push('/login')
}

onMounted(async () => {
  console.log('🟢 AdminView mounted')
  
  // По умолчанию комната 1
  currentRoomId.value = 'game_1'
  roomNumber.value = 1
  
  if (gameStore.roomId) {
    socketStore.connect(gameStore.roomId)
  }
  
  // Загружаем карту из комнаты по умолчанию
  await gameStore.loadFullState('game_1')
  
  if (socketStore.socket) {
    socketStore.socket.on('init_state', (data) => {
      if (data.map) gameStore.setMapData(data.map)
      if (data.players) gameStore.setPlayers(data.players)
      if (data.music) currentMusic.value = data.music
    })
  }
})

onUnmounted(() => {
  if (socketStore.socket) {
    socketStore.socket.off('init_state')
  }
})
</script>

<style scoped>
.admin-panel { min-height: 100vh; background: #0a0a1a; }
.admin-header { background: #1a1a2e; color: white; padding: 12px 24px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; }
.admin-header h1 { margin: 0; font-size: 20px; }
.header-actions { display: flex; gap: 8px; flex-wrap: wrap; }
.admin-grid { display: grid; grid-template-columns: 2fr 1fr; gap: 20px; padding: 20px 24px; max-width: 1600px; margin: 0 auto; }
@media (max-width: 1024px) { .admin-grid { grid-template-columns: 1fr; } }
.card { background: #1a1a2e; border-radius: 12px; padding: 20px; border: 1px solid #2a2a4e; }
.card h3 { margin: 0 0 16px 0; color: #e0e0e0; }
.card h4 { margin: 12px 0 8px 0; color: #aaa; }

.room-select { background: #2a2a4e; padding: 12px; border-radius: 8px; margin-bottom: 16px; }
.room-select label { color: #aaa; display: block; margin-bottom: 6px; font-size: 13px; }
.room-input-group { display: flex; gap: 8px; }
.room-input-group .input-field { flex: 1; background: #1a1a2e; border: 1px solid #3a3a5e; color: #e0e0e0; padding: 8px 12px; border-radius: 6px; }
.room-info { margin-top: 6px; color: #4caf50; font-size: 14px; }

.map-info { display: flex; gap: 16px; color: #666; font-size: 13px; margin-bottom: 12px; }
.texture-palette { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 16px; }
.texture-item { cursor: pointer; padding: 4px 12px 4px 6px; border-radius: 6px; border: 2px solid transparent; display: flex; align-items: center; gap: 6px; font-size: 13px; background: #2a2a4e; color: #ccc; transition: all 0.2s; }
.texture-item:hover { background: #3a3a5e; }
.texture-item.active { border-color: #4caf50; background: #1a3a2e; }
.texture-preview { width: 24px; height: 24px; border-radius: 4px; border: 1px solid #444; }
.map-container { width: 100%; height: 450px; border-radius: 8px; overflow: hidden; background: #0a0a1a; }

.players-section { margin-bottom: 16px; }
.player-actions { display: flex; gap: 8px; margin-bottom: 8px; }
.player-actions .input-field { flex: 1; background: #2a2a4e; border: 1px solid #3a3a5e; color: #e0e0e0; padding: 8px 12px; border-radius: 6px; }
.player-list { margin: 8px 0; max-height: 300px; overflow-y: auto; }
.player-item { display: flex; justify-content: space-between; align-items: center; padding: 8px 12px; background: #2a2a4e; border-radius: 6px; margin-bottom: 4px; }
.player-info { display: flex; align-items: center; gap: 8px; }
.player-color { width: 16px; height: 16px; border-radius: 50%; border: 1px solid #444; flex-shrink: 0; }
.player-name { color: #e0e0e0; font-weight: 500; font-size: 14px; }
.player-pos { color: #666; font-size: 12px; font-family: monospace; }
.player-controls { display: flex; align-items: center; gap: 8px; }
.hp-control { display: flex; align-items: center; gap: 4px; }
.hp-value { color: #e0e0e0; font-weight: bold; min-width: 40px; text-align: center; font-size: 13px; }
.empty-message { color: #444; text-align: center; padding: 12px; background: #1a1a2e; border-radius: 6px; }

.music-section { margin: 16px 0; padding-top: 16px; border-top: 1px solid #2a2a4e; }
.current-music { margin-top: 6px; font-size: 13px; color: #4caf50; word-break: break-all; }
.game-status { padding-top: 16px; border-top: 1px solid #2a2a4e; font-size: 14px; color: #666; }
.game-status p { margin: 4px 0; }
.game-status strong { color: #aaa; }

.btn { padding: 8px 16px; border: none; border-radius: 6px; cursor: pointer; font-size: 13px; transition: all 0.2s; font-weight: 500; white-space: nowrap; }
.btn:hover { opacity: 0.85; transform: translateY(-1px); }
.btn-sm { padding: 4px 10px; font-size: 12px; }
.btn-primary { background: #2196f3; color: white; }
.btn-success { background: #4caf50; color: white; }
.btn-danger { background: #ef5350; color: white; }
.btn-warning { background: #ffa726; color: #1a1a2e; }
.btn-info { background: #26c6da; color: #1a1a2e; }

.input-field { padding: 8px 12px; border: 1px solid #3a3a5e; border-radius: 6px; font-size: 14px; background: #2a2a4e; color: #e0e0e0; width: 100%; box-sizing: border-box; }
.input-field:focus { outline: none; border-color: #2196f3; }

.modal-overlay { position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.6); display: flex; align-items: center; justify-content: center; z-index: 1000; }
.modal { background: #1a1a2e; padding: 32px; border-radius: 12px; max-width: 400px; width: 90%; border: 1px solid #2a2a4e; }
.modal h2 { margin: 0 0 16px 0; color: #e0e0e0; }
.modal p { color: #666; margin-bottom: 8px; }
.modal p strong { color: #4caf50; }
.modal-actions { display: flex; gap: 12px; margin-top: 16px; justify-content: flex-end; }
.modal-actions .btn { min-width: 80px; }
</style>
