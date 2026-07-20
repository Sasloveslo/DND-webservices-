import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

interface Player {
  id: number | string
  name: string
  hp: number
  maxHp?: number
  position?: { q: number; r: number }
}

interface Piece {
  id: string
  q: number
  r: number
  playerId?: string
}

export const useGameStore = defineStore('game', () => {
  // Состояние
  const players = ref<Player[]>([])
  const pieces = ref<Record<string, Piece>>({})
  const mapData = ref<Record<string, string>>({})
  const currentTurn = ref<string | null>(null)
  const isAnimating = ref(false)

  // Геттеры
  const getPlayerById = computed(() => {
    return (id: string | number) => players.value.find(p => p.id === id)
  })

  const getPieceById = computed(() => {
    return (id: string) => pieces.value[id]
  })

  // Действия
  function setPlayers(newPlayers: Player[]) {
    players.value = newPlayers
  }

  function addPlayer(player: Player) {
    players.value.push(player)
  }

  function updatePlayerHP(playerId: string | number, hp: number) {
    const player = players.value.find(p => p.id === playerId)
    if (player) {
      player.hp = Math.max(0, hp)
    }
  }

  function setPieces(newPieces: Record<string, Piece>) {
    pieces.value = newPieces
  }

  function updatePiecePosition(pieceId: string, q: number, r: number) {
    if (pieces.value[pieceId]) {
      pieces.value[pieceId].q = q
      pieces.value[pieceId].r = r
    }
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
    pieces.value = {}
    mapData.value = {}
    currentTurn.value = null
  }

  return {
    players,
    pieces,
    mapData,
    currentTurn,
    isAnimating,
    getPlayerById,
    getPieceById,
    setPlayers,
    addPlayer,
    updatePlayerHP,
    setPieces,
    updatePiecePosition,
    setMapData,
    updateMapHex,
    resetGame
  }
})
