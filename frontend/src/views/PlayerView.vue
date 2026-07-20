<template>
  <div class="player-view">
    <div v-if="!mapLoaded" class="map-select-overlay">
      <div class="map-select-modal">
        <h2>Выберите карту</h2>
        <p>Комната: {{ roomId }}</p>
        <p>Доступные карты: {{ gameStore.mapsList.length }}</p>
        <div class="map-list">
          <div 
            v-for="map in gameStore.mapsList" 
            :key="map.id"
            class="map-item"
            @click="selectMap(map.id)"
          >
            <span class="map-name">{{ map.name }}</span>
            <span class="map-info">{{ Object.keys(map.map_data).length }} гексов</span>
          </div>
          <div v-if="gameStore.mapsList.length === 0" class="empty-message">
            Нет сохранённых карт. Обратитесь к мастеру.
          </div>
        </div>
      </div>
    </div>

    <template v-else>
      <header class="player-header">
        <h1>{{ gameStore.mapName || 'Карта' }}</h1>
        <div class="header-right">
          <span class="player-count">{{ gameStore.players.length }}</span>
          <button @click="logout" class="btn btn-danger">Выйти</button>
        </div>
      </header>

      <div class="game-container">
        <div v-if="topLeftPlayer" class="player-corner corner-top-left">
          <div class="player-avatar" :style="{ background: topLeftPlayer.color }">
            {{ topLeftPlayer.name.charAt(0).toUpperCase() }}
          </div>
          <div class="player-name">{{ topLeftPlayer.name }}</div>
          <div class="player-hp">❤️ {{ topLeftPlayer.hp }}</div>
        </div>

        <div v-if="bottomLeftPlayer" class="player-corner corner-bottom-left">
          <div class="player-avatar" :style="{ background: bottomLeftPlayer.color }">
            {{ bottomLeftPlayer.name.charAt(0).toUpperCase() }}
          </div>
          <div class="player-name">{{ bottomLeftPlayer.name }}</div>
          <div class="player-hp">❤️ {{ bottomLeftPlayer.hp }}</div>
        </div>

        <div v-if="topRightPlayer" class="player-corner corner-top-right">
          <div class="player-avatar" :style="{ background: topRightPlayer.color }">
            {{ topRightPlayer.name.charAt(0).toUpperCase() }}
          </div>
          <div class="player-name">{{ topRightPlayer.name }}</div>
          <div class="player-hp">❤️ {{ topRightPlayer.hp }}</div>
        </div>

        <div v-if="bottomRightPlayer" class="player-corner corner-bottom-right">
          <div class="player-avatar" :style="{ background: bottomRightPlayer.color }">
            {{ bottomRightPlayer.name.charAt(0).toUpperCase() }}
          </div>
          <div class="player-name">{{ bottomRightPlayer.name }}</div>
          <div class="player-hp">❤️ {{ bottomRightPlayer.hp }}</div>
        </div>

        <div class="map-wrapper">
          <div class="rhombus-border">
            <div class="rhombus-map">
              <HexGrid 
                ref="hexGridRef"
                :editable="false"
                @hex-click="onHexClick"
              />
            </div>
          </div>
        </div>

        <div v-if="currentMusic" class="music-overlay">
          🎵 {{ currentMusic }}
        </div>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useGameStore } from '../stores/game'
import { useSocketStore } from '../stores/socket'
import HexGrid from '../components/HexGrid.vue'

const router = useRouter()
const gameStore = useGameStore()
const socketStore = useSocketStore()

const roomId = ref(localStorage.getItem('roomId') || '')
const currentMusic = ref('')
const mapLoaded = ref(false)
const hexGridRef = ref<InstanceType<typeof HexGrid> | null>(null)

const topLeftPlayer = computed(() => gameStore.players[0] || null)
const bottomLeftPlayer = computed(() => gameStore.players[1] || null)
const topRightPlayer = computed(() => gameStore.players[2] || null)
const bottomRightPlayer = computed(() => gameStore.players[3] || null)

const onHexClick = (q: number, r: number) => {
  console.log('Clicked hex:', q, r)
}

const selectMap = async (mapId: number) => {
  console.log('📂 Selecting map:', mapId)
  const success = await gameStore.loadMapById(mapId)
  if (success) {
    mapLoaded.value = true
    console.log('✅ Map loaded:', gameStore.mapName, 'Гексов:', Object.keys(gameStore.mapData).length)
    hexGridRef.value?.renderGrid(gameStore.mapData)
  } else {
    console.error('❌ Failed to load map')
  }
}

const logout = () => {
  localStorage.clear()
  socketStore.disconnect()
  router.push('/login')
}

onMounted(async () => {
  console.log('🟢 PlayerView mounted')
  console.log('🟢 RoomId from localStorage:', localStorage.getItem('roomId'))
  console.log('🟢 RoomId from ref:', roomId.value)
  console.log('🟢 RoomId from store:', gameStore.roomId)
  
  // Убеждаемся, что roomId есть
  const currentRoomId = roomId.value || gameStore.roomId || localStorage.getItem('roomId')
  
  if (currentRoomId) {
    // Подключаем сокет
    socketStore.connect(currentRoomId)
    
    // Загружаем список карт
    console.log('🟢 Loading maps list for room:', currentRoomId)
    const maps = await gameStore.getMapsList(currentRoomId)
    console.log('🟢 Maps list:', maps)
    
    if (gameStore.mapsList.length > 0) {
      await selectMap(gameStore.mapsList[0].id)
    } else {
      console.warn('⚠️ No maps found for room:', currentRoomId)
    }
  } else {
    console.error('❌ No roomId found!')
    alert('Ошибка: ID комнаты не найден. Попробуйте войти заново.')
  }
  
  if (socketStore.socket) {
    socketStore.socket.on('init_state', (data) => {
      console.log('📡 Init state received:', data)
      if (data.map) gameStore.setMapData(data.map)
      if (data.players) gameStore.setPlayers(data.players)
      if (data.music) currentMusic.value = data.music
    })
    
    socketStore.socket.on('map_updated', (data) => {
      if (data.hex) gameStore.updateMapHex(data.hex.q, data.hex.r, data.hex.texture)
    })
    
    socketStore.socket.on('player_added', (data) => {
      gameStore.addPlayer(data.name, data.q, data.r)
    })
    
    socketStore.socket.on('player_removed', (data) => {
      gameStore.removePlayer(data.id)
    })
    
    socketStore.socket.on('hp_updated', (data) => {
      gameStore.updatePlayerHP(data.player_id, data.hp_value)
    })
    
    socketStore.socket.on('music_updated', (data) => {
      currentMusic.value = data.url
    })
  }
})

onUnmounted(() => {
  if (socketStore.socket) {
    socketStore.socket.off('init_state')
    socketStore.socket.off('map_updated')
    socketStore.socket.off('player_added')
    socketStore.socket.off('player_removed')
    socketStore.socket.off('hp_updated')
    socketStore.socket.off('music_updated')
  }
})
</script>

<style scoped>
.player-view {
  height: 100vh;
  width: 100vw;
  background: #0a0a1a;
  display: flex;
  flex-direction: column;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  overflow: hidden;
  position: relative;
  margin: 0;
  padding: 0;
}

.map-select-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(10, 10, 26, 0.95);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}

.map-select-modal {
  background: #1a1a2e;
  padding: 40px;
  border-radius: 16px;
  max-width: 500px;
  width: 90%;
  border: 1px solid #2a2a4e;
}

.map-select-modal h2 {
  color: #e0e0e0;
  margin: 0 0 8px 0;
}

.map-select-modal p {
  color: #666;
  margin: 4px 0;
}

.map-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: 300px;
  overflow-y: auto;
  margin-top: 12px;
}

.map-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: #2a2a4e;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  border: 2px solid transparent;
}

.map-item:hover {
  background: #3a3a5e;
  transform: translateX(4px);
}

.map-name {
  color: #e0e0e0;
  font-size: 16px;
  font-weight: 500;
}

.map-info {
  color: #666;
  font-size: 13px;
}

.empty-message {
  color: #444;
  text-align: center;
  padding: 30px;
}

.player-header {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  z-index: 20;
  padding: 6px 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: transparent;
  pointer-events: none;
}

.player-header h1,
.player-header .header-right {
  pointer-events: auto;
}

.player-header h1 {
  margin: 0;
  font-size: 16px;
  font-weight: 500;
  color: rgba(255,255,255,0.25);
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.player-count {
  color: rgba(255,255,255,0.2);
  font-size: 13px;
}

.btn {
  padding: 3px 12px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  transition: all 0.2s;
  background: rgba(255,255,255,0.04);
  color: rgba(255,255,255,0.3);
}

.btn:hover {
  background: rgba(255,255,255,0.08);
}

.btn-danger:hover {
  background: #ef5350;
  color: white;
}

.game-container {
  flex: 1;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100vh;
  width: 100vw;
  padding: 0;
  margin: 0;
}

.map-wrapper {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 6px;
  margin: 0;
  position: relative;
}

.rhombus-border {
  width: 100%;
  height: 100%;
  clip-path: polygon(50% 0%, 100% 50%, 50% 100%, 0% 50%);
  background: linear-gradient(135deg, rgba(100,200,255,0.2), rgba(50,100,255,0.05));
  padding: 2px;
  position: relative;
}

.rhombus-border::before {
  content: '';
  position: absolute;
  inset: 0;
  clip-path: polygon(50% 0%, 100% 50%, 50% 100%, 0% 50%);
  background: transparent;
  border: 1.5px solid rgba(100,200,255,0.1);
  box-shadow: 0 0 30px rgba(50,150,255,0.03), inset 0 0 60px rgba(50,150,255,0.02);
  pointer-events: none;
  z-index: 2;
}

.rhombus-map {
  width: 100%;
  height: 100%;
  clip-path: polygon(50% 0%, 100% 50%, 50% 100%, 0% 50%);
  background: transparent;
  position: relative;
  z-index: 1;
}

.rhombus-map :deep(.hex-grid-container) {
  background: transparent !important;
  min-height: unset !important;
  border-radius: 0 !important;
  width: 100% !important;
  height: 100% !important;
}

.rhombus-map :deep(.hex-grid-container canvas) {
  background: transparent !important;
}

.player-corner {
  position: absolute;
  z-index: 15;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1px;
}

.corner-top-left { top: 48px; left: 8px; }
.corner-bottom-left { bottom: 40px; left: 8px; }
.corner-top-right { top: 48px; right: 8px; }
.corner-bottom-right { bottom: 40px; right: 8px; }

.player-avatar {
  width: 56px;
  height: 56px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: bold;
  font-size: 24px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.6);
  border: 2px solid rgba(255,255,255,0.06);
  transition: transform 0.2s;
  cursor: pointer;
}

.player-avatar:hover { transform: scale(1.08); }

.player-name {
  color: rgba(255,255,255,0.35);
  font-size: 11px;
  font-weight: 500;
  text-shadow: 0 2px 12px rgba(0,0,0,0.9);
  margin-top: 1px;
}

.player-hp {
  color: #ff6b6b;
  font-size: 12px;
  font-weight: 600;
  text-shadow: 0 2px 12px rgba(0,0,0,0.9);
  background: rgba(0,0,0,0.2);
  padding: 0 8px;
  border-radius: 10px;
}

.music-overlay {
  position: absolute;
  bottom: 10px;
  left: 50%;
  transform: translateX(-50%);
  background: rgba(0,0,0,0.3);
  backdrop-filter: blur(4px);
  color: rgba(76,175,80,0.4);
  padding: 2px 14px;
  border-radius: 16px;
  font-size: 12px;
  border: 1px solid rgba(76,175,80,0.04);
  z-index: 15;
}

@media (max-width: 768px) {
  .player-avatar { width: 42px; height: 42px; font-size: 18px; }
  .player-name { font-size: 9px; }
  .player-hp { font-size: 10px; padding: 0 6px; }
  .corner-top-left, .corner-bottom-left { left: 4px; }
  .corner-top-right, .corner-bottom-right { right: 4px; }
  .corner-top-left, .corner-top-right { top: 40px; }
  .corner-bottom-left, .corner-bottom-right { bottom: 32px; }
  .map-select-modal { padding: 24px; }
}

@media (max-width: 480px) {
  .player-avatar { width: 32px; height: 32px; font-size: 14px; border-width: 1.5px; }
  .player-name { font-size: 8px; }
  .player-hp { font-size: 9px; padding: 0 4px; }
  .player-header h1 { font-size: 13px; }
  .map-select-modal { padding: 16px; }
  .map-item { padding: 8px 12px; }
  .map-name { font-size: 14px; }
}
</style>
