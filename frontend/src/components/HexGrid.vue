<template>
  <div class="hex-grid-container" ref="containerRef">
    <canvas ref="canvasRef"></canvas>
    <div v-if="debug" class="debug-info">
      Гексов: {{ Object.keys(gameStore.mapData).length }} | Игроков: {{ gameStore.players.length }}
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch, nextTick, onUnmounted } from 'vue'
import { useGameStore } from '../stores/game'

const props = defineProps<{
  editable?: boolean
  selectedTexture?: string
}>()

const emit = defineEmits<{
  (e: 'hexClick', q: number, r: number): void
}>()

const canvasRef = ref<HTMLCanvasElement | null>(null)
const containerRef = ref<HTMLDivElement | null>(null)
const gameStore = useGameStore()

const debug = ref(false)

// ============ ПАРАМЕТРЫ СЕТКИ ============
const HEX_SIZE = 28
let ctx: CanvasRenderingContext2D | null = null
let width = 0
let height = 0
let offsetX = 0
let offsetY = 0
let cols = 0
let rows = 0

// ============ DRAG ============
let isDragging = false
let dragStartX = 0
let dragStartY = 0
let dragOffsetX = 0
let dragOffsetY = 0

// ============ КОНВЕРТАЦИЯ КООРДИНАТ ============
function hexToPixel(q: number, r: number) {
  const x = HEX_SIZE * (Math.sqrt(3) * q + Math.sqrt(3) / 2 * r)
  const y = HEX_SIZE * (3 / 2 * r)
  return { x, y }
}

function pixelToHex(px: number, py: number) {
  const q = (Math.sqrt(3) / 3 * px - 1 / 3 * py) / HEX_SIZE
  const r = (2 / 3 * py) / HEX_SIZE
  return hexRound(q, r)
}

function hexRound(q: number, r: number) {
  const s = -q - r
  const rq = Math.round(q)
  const rr = Math.round(r)
  const rs = Math.round(s)
  
  const qDiff = Math.abs(rq - q)
  const rDiff = Math.abs(rr - r)
  const sDiff = Math.abs(rs - s)
  
  if (qDiff > rDiff && qDiff > sDiff) {
    return { q: -rr - rs, r: rr }
  } else if (rDiff > sDiff) {
    return { q: rq, r: -rq - rs }
  } else {
    return { q: rq, r: rr }
  }
}

// ============ ОТРИСОВКА ============
function drawHex(q: number, r: number, color: string, strokeColor: string = 'rgba(255,255,255,0.05)') {
  if (!ctx) return
  
  const pos = hexToPixel(q, r)
  const cx = pos.x + offsetX + dragOffsetX
  const cy = pos.y + offsetY + dragOffsetY
  
  ctx.beginPath()
  for (let i = 0; i < 6; i++) {
    const angle = Math.PI / 180 * (60 * i - 30)
    const x = cx + HEX_SIZE * Math.cos(angle)
    const y = cy + HEX_SIZE * Math.sin(angle)
    if (i === 0) ctx.moveTo(x, y)
    else ctx.lineTo(x, y)
  }
  ctx.closePath()
  ctx.fillStyle = color
  ctx.fill()
  ctx.strokeStyle = strokeColor
  ctx.lineWidth = 0.5
  ctx.stroke()
}

function lightenColor(hex: string, percent: number): string {
  const num = parseInt(hex.replace('#', ''), 16)
  const amt = Math.round(2.55 * percent)
  const R = Math.min(255, (num >> 16) + amt)
  const G = Math.min(255, ((num >> 8) & 0x00FF) + amt)
  const B = Math.min(255, (num & 0x0000FF) + amt)
  return `#${(1 << 24 | R << 16 | G << 8 | B).toString(16).slice(1)}`
}

function darkenColor(hex: string, percent: number): string {
  const num = parseInt(hex.replace('#', ''), 16)
  const amt = Math.round(2.55 * percent)
  const R = Math.max(0, (num >> 16) - amt)
  const G = Math.max(0, ((num >> 8) & 0x00FF) - amt)
  const B = Math.max(0, (num & 0x0000FF) - amt)
  return `#${(1 << 24 | R << 16 | G << 8 | B).toString(16).slice(1)}`
}

function drawPlayer(q: number, r: number, player: any) {
  if (!ctx) return
  
  const pos = hexToPixel(q, r)
  const cx = pos.x + offsetX + dragOffsetX
  const cy = pos.y + offsetY + dragOffsetY
  const radius = HEX_SIZE * 0.5
  
  // Тень
  ctx.shadowColor = 'rgba(0,0,0,0.4)'
  ctx.shadowBlur = 12
  ctx.shadowOffsetX = 2
  ctx.shadowOffsetY = 2
  
  const gradient = ctx.createRadialGradient(
    cx - radius * 0.3, cy - radius * 0.3, 0,
    cx, cy, radius
  )
  gradient.addColorStop(0, lightenColor(player.color, 50))
  gradient.addColorStop(1, player.color)
  
  ctx.beginPath()
  ctx.arc(cx, cy, radius, 0, Math.PI * 2)
  ctx.fillStyle = gradient
  ctx.fill()
  ctx.strokeStyle = darkenColor(player.color, 30)
  ctx.lineWidth = 2
  ctx.stroke()
  
  ctx.shadowColor = 'transparent'
  ctx.shadowBlur = 0
  ctx.shadowOffsetX = 0
  ctx.shadowOffsetY = 0
  
  // Блик
  ctx.beginPath()
  ctx.arc(cx - radius * 0.2, cy - radius * 0.25, radius * 0.15, 0, Math.PI * 2)
  ctx.fillStyle = 'rgba(255,255,255,0.3)'
  ctx.fill()
  
  // Буква
  ctx.fillStyle = 'white'
  ctx.font = `bold ${radius * 0.8}px Arial`
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'
  ctx.fillText(player.name.charAt(0).toUpperCase(), cx, cy - 1)
  
  // HP
  if (player.hp !== undefined) {
    const hpText = `${player.hp}`
    ctx.fillStyle = 'rgba(255,255,255,0.7)'
    ctx.font = `${radius * 0.4}px Arial`
    ctx.textAlign = 'center'
    ctx.textBaseline = 'bottom'
    ctx.fillText('❤️' + hpText, cx, cy - radius + 6)
  }
}

function renderGrid(mapData: Record<string, string> = {}) {
  if (!ctx) return
  
  ctx.clearRect(0, 0, width, height)
  
  // Гексы
  for (let r = 0; r < rows; r++) {
    for (let q = 0; q < cols; q++) {
      const hexQ = q - Math.floor(r / 2)
      const hexR = r
      const key = `${hexQ},${hexR}`
      const color = mapData[key] || '#1a1a2e'
      drawHex(hexQ, hexR, color)
    }
  }
  
  // Игроки
  gameStore.players.forEach(player => {
    drawPlayer(player.q, player.r, player)
  })
}

// ============ INIT CANVAS ============
function initCanvas() {
  const canvas = canvasRef.value
  if (!canvas) return
  
  const container = containerRef.value
  if (!container) return
  
  const rect = container.getBoundingClientRect()
  if (rect.width === 0 || rect.height === 0) {
    setTimeout(initCanvas, 50)
    return
  }
  
  const dpr = window.devicePixelRatio || 1
  
  width = rect.width * dpr
  height = rect.height * dpr
  
  canvas.width = width
  canvas.height = height
  canvas.style.width = rect.width + 'px'
  canvas.style.height = rect.height + 'px'
  
  ctx = canvas.getContext('2d')!
  ctx.scale(dpr, dpr)
  
  cols = Math.ceil(width / (HEX_SIZE * Math.sqrt(3))) + 2
  rows = Math.ceil(height / (HEX_SIZE * 1.5)) + 2
  
  offsetX = width / 2 / dpr
  offsetY = height / 2 / dpr
  
  dragOffsetX = 0
  dragOffsetY = 0
  
  renderGrid(gameStore.mapData)
}

// ============ DRAG EVENTS ============
function onMouseDown(e: MouseEvent) {
  const canvas = canvasRef.value
  if (!canvas) return
  
  isDragging = true
  const rect = canvas.getBoundingClientRect()
  dragStartX = e.clientX - rect.left
  dragStartY = e.clientY - rect.top
  canvas.style.cursor = 'grabbing'
}

function onMouseMove(e: MouseEvent) {
  const canvas = canvasRef.value
  if (!canvas) return
  
  const rect = canvas.getBoundingClientRect()
  const x = e.clientX - rect.left
  const y = e.clientY - rect.top
  
  if (isDragging) {
    const dx = x - dragStartX
    const dy = y - dragStartY
    dragOffsetX += dx
    dragOffsetY += dy
    dragStartX = x
    dragStartY = y
    renderGrid(gameStore.mapData)
  } else {
    // Ховер эффект
    canvas.style.cursor = 'grab'
  }
}

function onMouseUp() {
  isDragging = false
  const canvas = canvasRef.value
  if (canvas) {
    canvas.style.cursor = 'grab'
  }
}

function onMouseLeave() {
  isDragging = false
  const canvas = canvasRef.value
  if (canvas) {
    canvas.style.cursor = 'default'
  }
}

// ============ CLICK ============
function onCanvasClick(event: MouseEvent) {
  if (isDragging) return
  
  const canvas = canvasRef.value
  if (!canvas) return
  
  const rect = canvas.getBoundingClientRect()
  const x = (event.clientX - rect.left) * (canvas.width / rect.width)
  const y = (event.clientY - rect.top) * (canvas.height / rect.height)
  
  const dpr = window.devicePixelRatio || 1
  const pixelX = x / dpr - offsetX - dragOffsetX
  const pixelY = y / dpr - offsetY - dragOffsetY
  
  const hex = pixelToHex(pixelX, pixelY)
  if (hex) {
    emit('hexClick', hex.q, hex.r)
  }
}

// ============ RESIZE ============
const resizeObserver = ref<ResizeObserver | null>(null)

// ============ LIFECYCLE ============
onMounted(() => {
  nextTick(() => {
    setTimeout(initCanvas, 50)
    
    const canvas = canvasRef.value
    if (canvas) {
      canvas.addEventListener('mousedown', onMouseDown)
      canvas.addEventListener('mousemove', onMouseMove)
      canvas.addEventListener('mouseup', onMouseUp)
      canvas.addEventListener('mouseleave', onMouseLeave)
      canvas.addEventListener('click', onCanvasClick)
    }
    
    if (containerRef.value) {
      resizeObserver.value = new ResizeObserver(() => {
        initCanvas()
      })
      resizeObserver.value.observe(containerRef.value)
    }
  })
})

onUnmounted(() => {
  const canvas = canvasRef.value
  if (canvas) {
    canvas.removeEventListener('mousedown', onMouseDown)
    canvas.removeEventListener('mousemove', onMouseMove)
    canvas.removeEventListener('mouseup', onMouseUp)
    canvas.removeEventListener('mouseleave', onMouseLeave)
    canvas.removeEventListener('click', onCanvasClick)
  }
  if (resizeObserver.value) {
    resizeObserver.value.disconnect()
  }
})

watch(() => gameStore.mapData, () => {
  renderGrid(gameStore.mapData)
}, { deep: true })

watch(() => gameStore.players, () => {
  renderGrid(gameStore.mapData)
}, { deep: true })

defineExpose({
  renderGrid,
  initCanvas,
  resetView: () => {
    dragOffsetX = 0
    dragOffsetY = 0
    renderGrid(gameStore.mapData)
  }
})
</script>

<style scoped>
.hex-grid-container {
  width: 100%;
  height: 100%;
  position: relative;
  background: transparent;
  overflow: hidden;
}

.hex-grid-container canvas {
  width: 100%;
  height: 100%;
  display: block;
  cursor: grab;
  background: transparent;
}

.debug-info {
  position: absolute;
  bottom: 8px;
  left: 8px;
  background: rgba(0,0,0,0.5);
  color: rgba(255,255,255,0.4);
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 10px;
  font-family: monospace;
  pointer-events: none;
  z-index: 10;
}
</style>
