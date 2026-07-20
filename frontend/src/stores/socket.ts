import { defineStore } from 'pinia'
import { ref } from 'vue'
import { io, Socket } from 'socket.io-client'
import { useGameStore } from './game'

export const useSocketStore = defineStore('socket', () => {
  const socket = ref<Socket | null>(null)
  const roomId = ref<string | null>(null)
  const isConnected = ref(false)
  const gameStore = useGameStore()

  function connect(roomIdParam: string) {
    if (socket.value) {
      disconnect()
    }

    roomId.value = roomIdParam
    
    socket.value = io('/', {
      path: '/socket.io',
      transports: ['websocket'],
      autoConnect: true
    })

    socket.value.on('connect', () => {
      isConnected.value = true
      console.log('Socket connected!')
      
      // Присоединяемся к комнате
      socket.value?.emit('join_room', { room_id: roomIdParam })
    })

    socket.value.on('disconnect', () => {
      isConnected.value = false
      console.log('Socket disconnected')
    })

    socket.value.on('init_state', (data) => {
      console.log('Initial state received:', data)
      
      if (data.pieces) {
        gameStore.setPieces(data.pieces)
      }
      if (data.hp) {
        // Преобразуем объект HP в массив игроков
        const players = Object.entries(data.hp).map(([id, hp]) => ({
          id,
          name: `Player ${id}`,
          hp: Number(hp)
        }))
        gameStore.setPlayers(players)
      }
      if (data.map) {
        gameStore.setMapData(data.map)
      }
    })

    socket.value.on('piece_moved', (data) => {
      console.log('Piece moved:', data)
      gameStore.updatePiecePosition(data.piece_id, data.to_q, data.to_r)
    })

    socket.value.on('hp_updated', (data) => {
      console.log('HP updated:', data)
      gameStore.updatePlayerHP(data.player_id, data.hp_value)
    })

    socket.value.on('map_updated', (data) => {
      console.log('Map updated:', data)
      if (data.hex) {
        gameStore.updateMapHex(data.hex.q, data.hex.r, data.hex.texture)
      }
    })

    socket.value.on('music_updated', (data) => {
      console.log('Music updated:', data.url)
      // Здесь можно обновить аудиоплеер
    })
  }

  function disconnect() {
    if (socket.value) {
      socket.value.disconnect()
      socket.value = null
      isConnected.value = false
      roomId.value = null
    }
  }

  function emit(event: string, data: any) {
    if (socket.value && isConnected.value) {
      socket.value.emit(event, data)
    } else {
      console.warn('Socket not connected, cannot emit:', event)
    }
  }

  return {
    socket,
    roomId,
    isConnected,
    connect,
    disconnect,
    emit
  }
})
