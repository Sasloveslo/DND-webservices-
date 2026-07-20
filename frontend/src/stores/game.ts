import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export interface Player {
  id: string | number
  name: string
  hp: number
  maxHp: number
  q: number
  r: number
  color: string
  isActive: boolean
}

export const useGameStore = defineStore('game', () => {
  const players = ref<Player[]>([])
  const mapData = ref<Record<string, string>>({})
  const currentTurn = ref<string | number | null>(null)
  const isAnimating = ref(false)
  const roomId = ref(localStorage.getItem('roomId') || '')
  const mapName = ref('')
  const mapsList = ref<any[]>([])

  const playerColors = [
    '#e74c3c', '#3498db', '#2ecc71', '#f39c12', 
    '#9b59b6', '#1abc9c', '#e67e22', '#e84393',
    '#00b894', '#6c5ce7'
  ]

  const getPlayerById = computed(() => {
    return (id: string | number) => players.value.find(p => p.id === id)
  })

  const activePlayers = computed(() => {
    return players.value.filter(p => p.isActive !== false)
  })

  // ============ API МЕТОДЫ ============
  async function loadMapFromDB(roomIdParam: string) {
    try {
      const response = await fetch(`/api/maps/${roomIdParam}`)
      if (response.ok) {
        const data = await response.json()
        if (data) {
          mapData.value = data.map_data || {}
          mapName.value = data.name || ''
          return true
        }
      }
      return false
    } catch (error) {
      console.error('Failed to load map from DB:', error)
      return false
    }
  }

  async function loadMapById(mapId: number) {
    try {
      const response = await fetch(`/api/maps/id/${mapId}`)
      if (response.ok) {
        const data = await response.json()
        if (data) {
          mapData.value = data.map_data || {}
          mapName.value = data.name || ''
          return true
        }
      }
      return false
    } catch (error) {
      console.error('Failed to load map by ID:', error)
      return false
    }
  }

  async function saveMapToDB(name: string) {
    try {
      const response = await fetch('/api/maps/save', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          room_id: roomId.value,
          name: name,
          map_data: mapData.value
        })
      })
      if (response.ok) {
        mapName.value = name
        return true
      }
      return false
    } catch (error) {
      console.error('Failed to save map to DB:', error)
      return false
    }
  }

  async function loadPlayersFromDB(roomIdParam: string) {
    try {
      const response = await fetch(`/api/maps/${roomIdParam}/players`)
      if (response.ok) {
        const data = await response.json()
        if (data && data.length > 0) {
          players.value = data.map((p: any) => ({
            id: p.id,
            name: p.name,
            hp: p.hp,
            maxHp: p.max_hp,
            q: p.pos_q,
            r: p.pos_r,
            color: p.color || playerColors[players.value.length % playerColors.length],
            isActive: p.is_active !== false
          }))
          return true
        }
      }
      return false
    } catch (error) {
      console.error('Failed to load players from DB:', error)
      return false
    }
  }

  async function savePlayersToDB() {
    try {
      const playersData = players.value.map(p => ({
        name: p.name,
        color: p.color,
        hp: p.hp,
        max_hp: p.maxHp,
        pos_q: p.q,
        pos_r: p.r
      }))
      
      const response = await fetch(`/api/maps/${roomId.value}/players`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(playersData)
      })
      return response.ok
    } catch (error) {
      console.error('Failed to save players to DB:', error)
      return false
    }
  }

  async function updateMusicInDB(url: string) {
    try {
      const response = await fetch(`/api/maps/${roomId.value}/music?music_url=${encodeURIComponent(url)}`, {
        method: 'POST'
      })
      return response.ok
    } catch (error) {
      console.error('Failed to update music:', error)
      return false
    }
  }

  async function getMapsList(roomIdParam: string) {
    try {
      const response = await fetch(`/api/maps/list/${roomIdParam}`)
      if (response.ok) {
        const data = await response.json()
        mapsList.value = data
        return data
      }
      return []
    } catch (error) {
      console.error('Failed to get maps list:', error)
      return []
    }
  }

  async function loadFullState(roomIdParam: string) {
    await loadMapFromDB(roomIdParam)
    await loadPlayersFromDB(roomIdParam)
  }

  // ============ ЛОКАЛЬНЫЕ ДЕЙСТВИЯ ============
  function addPlayer(name: string, q: number = 0, r: number = 0) {
    const id = Date.now()
    const colorIndex = players.value.length % playerColors.length
    const newPlayer: Player = {
      id,
      name,
      hp: 10,
      maxHp: 10,
      q,
      r,
      color: playerColors[colorIndex],
      isActive: true
    }
    players.value.push(newPlayer)
    return id
  }

  function removePlayer(id: string | number) {
    const index = players.value.findIndex(p => p.id === id)
    if (index !== -1) {
      players.value.splice(index, 1)
    }
  }

  function updatePlayerHP(id: string | number, hp: number) {
    const player = players.value.find(p => p.id === id)
    if (player) {
      player.hp = Math.max(0, Math.min(player.maxHp, hp))
    }
  }

  function movePlayer(id: string | number, q: number, r: number) {
    const player = players.value.find(p => p.id === id)
    if (player) {
      player.q = q
      player.r = r
    }
  }

  function setPlayers(newPlayers: Player[]) {
    players.value = newPlayers
  }

  function setMapData(newMap: Record<string, string>) {
    mapData.value = newMap
  }

  function updateMapHex(q: number, r: number, texture: string) {
    const key = `${q},${r}`
    mapData.value[key] = texture
  }

  function resetGame() {
    players.value = []
    mapData.value = {}
    currentTurn.value = null
  }

  function getNextColor(): string {
    const usedColors = players.value.map(p => p.color)
    for (const color of playerColors) {
      if (!usedColors.includes(color)) {
        return color
      }
    }
    return playerColors[players.value.length % playerColors.length]
  }

  return {
    players,
    mapData,
    currentTurn,
    isAnimating,
    roomId,
    mapName,
    mapsList,
    getPlayerById,
    activePlayers,
    loadMapFromDB,
    loadMapById,
    saveMapToDB,
    loadPlayersFromDB,
    savePlayersToDB,
    updateMusicInDB,
    getMapsList,
    loadFullState,
    addPlayer,
    removePlayer,
    updatePlayerHP,
    movePlayer,
    setPlayers,
    setMapData,
    updateMapHex,
    resetGame,
    getNextColor,
    playerColors
  }
})
