import { ref, computed } from 'vue'
import { useGameStore } from '../stores/game'

export function usePieces() {
  const gameStore = useGameStore()
  
  // Цвета для фишек
  const pieceColors = [
    '#e74c3c', // красный
    '#3498db', // синий
    '#2ecc71', // зелёный
    '#f39c12', // оранжевый
    '#9b59b6', // фиолетовый
    '#1abc9c', // бирюзовый
    '#e67e22', // морковный
    '#e84393', // розовый
  ]
  
  // Получить цвет фишки по индексу
  function getPieceColor(index: number): string {
    return pieceColors[index % pieceColors.length]
  }
  
  // Получить все фишки с их позициями
  const pieces = computed(() => {
    const result: Array<{ id: string; q: number; r: number; color: string; label: string }> = []
    
    // Берём фишки из gameStore
    Object.entries(gameStore.pieces).forEach(([id, piece], index) => {
      result.push({
        id,
        q: piece.q,
        r: piece.r,
        color: getPieceColor(index),
        label: `P${index + 1}`
      })
    })
    
    return result
  })
  
  // Добавить фишку
  function addPiece(q: number = 0, r: number = 0) {
    const id = `piece_${Date.now()}`
    gameStore.pieces[id] = { q, r }
    return id
  }
  
  // Переместить фишку
  function movePiece(id: string, q: number, r: number) {
    if (gameStore.pieces[id]) {
      gameStore.pieces[id] = { q, r }
    }
  }
  
  // Удалить фишку
  function removePiece(id: string) {
    delete gameStore.pieces[id]
  }
  
  return {
    pieces,
    addPiece,
    movePiece,
    removePiece,
    getPieceColor
  }
}
