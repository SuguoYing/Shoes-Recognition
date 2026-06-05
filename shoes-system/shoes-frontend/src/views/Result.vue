<template>
  <div class="result-page">
    <div class="container">
      <div class="page-header">
        <el-button class="back-btn" @click="router.push('/user')">
          <el-icon><ArrowLeft /></el-icon>
          个人中心
        </el-button>
        <h1>识别结果</h1>
        <p>以下是AI识别的详细信息</p>
      </div>

      <div v-if="loading" class="loading-container">
        <el-icon class="loading-icon" :size="60">
          <Loading />
        </el-icon>
        <p>正在加载识别结果...</p>
      </div>

      <div v-else-if="taskResults" class="result-container">
        <div class="task-info">
          <el-tag :type="getStatusType(taskResults.task_info?.status)">
            {{ getStatusText(taskResults.task_info?.status) }}
          </el-tag>
          <span class="processing-time" v-if="taskResults.task_info?.total_processing_ms">
            处理耗时: {{ (taskResults.task_info.total_processing_ms / 1000).toFixed(2) }}秒
          </span>
        </div>

        <div v-if="taskResults.shoes && taskResults.shoes.length > 0" class="shoes-container">
          <div class="image-section-full">
            <div class="image-container">
              <canvas ref="mainCanvasRef" class="result-canvas"></canvas>
            </div>
          </div>
          
          <div v-for="(shoe, index) in taskResults.shoes" :key="shoe.instance_id" class="shoe-card">
            <div class="shoe-header">
              <h3>鞋子 {{ shoe.sequence || index + 1 }}</h3>
              <el-tag v-if="shoe.is_primary" type="success" size="small">主要</el-tag>
            </div>

            <div class="result-main">
              <div class="info-section">
                <div class="info-card ai-result-card" style="display: none;">
                  <div class="card-header" @click="toggleAiResult(index)">
                    <h3>AI识别结果</h3>
                    <el-button text size="small">
                      <el-icon>
                        <component :is="showAiResult[index] ? 'ArrowUp' : 'ArrowDown'" />
                      </el-icon>
                      {{ showAiResult[index] ? '收起' : '展开' }}
                    </el-button>
                  </div>
                  <div v-show="showAiResult[index]" class="info-grid">
                    <div class="info-item">
                      <span class="label">鞋类类型</span>
                      <span class="value">{{ shoe.ai_recognition?.shoe_type?.value || '未识别' }}</span>
                      <span class="confidence" v-if="shoe.ai_recognition?.shoe_type?.confidence">
                        ({{ (shoe.ai_recognition.shoe_type.confidence * 100).toFixed(0) }}%)
                      </span>
                    </div>
                    <div class="info-item">
                      <span class="label">品牌</span>
                      <span class="value">{{ shoe.ai_recognition?.brand?.value || '未识别' }}</span>
                      <span class="confidence" v-if="shoe.ai_recognition?.brand?.confidence">
                        ({{ (shoe.ai_recognition.brand.confidence * 100).toFixed(0) }}%)
                      </span>
                    </div>
                    <div class="info-item">
                      <span class="label">颜色</span>
                      <span class="value">{{ shoe.ai_recognition?.color?.value || '未识别' }}</span>
                    </div>
                    <div class="info-item">
                      <span class="label">材质</span>
                      <span class="value">{{ shoe.ai_recognition?.material?.value || '未识别' }}</span>
                    </div>
                  </div>
                </div>

                <div class="info-card" v-if="shoe.user_supplements && hasUserSupplements(shoe.user_supplements)">
                  <h3>用户补充信息</h3>
                  <div class="info-grid">
                    <div class="info-item" v-if="shoe.user_supplements.manual_material">
                      <span class="label">指定材质</span>
                      <span class="value">{{ shoe.user_supplements.manual_material }}</span>
                    </div>
                    <div class="info-item" v-if="shoe.user_supplements.manual_dirt_level">
                      <span class="label">脏污程度</span>
                      <span class="value">{{ getDirtLevelText(shoe.user_supplements.manual_dirt_level) }}</span>
                    </div>
                    <div class="info-item full-width" v-if="shoe.user_supplements.manual_dirt_desc">
                      <span class="label">脏污描述</span>
                      <span class="value">{{ shoe.user_supplements.manual_dirt_desc }}</span>
                    </div>
                    <div class="info-item full-width" v-if="shoe.user_supplements.user_notes">
                      <span class="label">备注</span>
                      <span class="value">{{ shoe.user_supplements.user_notes }}</span>
                    </div>
                  </div>
                </div>

                <div class="info-card">
                  <h3>最终属性</h3>
                  <div class="info-grid">
                    <div class="info-item">
                      <span class="label">鞋类类型</span>
                      <span class="value">{{ shoe.final_attributes?.shoe_type || '未识别' }}</span>
                    </div>
                    <div class="info-item">
                      <span class="label">品牌</span>
                      <span class="value">{{ shoe.final_attributes?.brand || '未识别' }}</span>
                    </div>
                    <div class="info-item">
                      <span class="label">材质</span>
                      <span class="value">{{ shoe.final_attributes?.material || '未识别' }}</span>
                    </div>
                    <div class="info-item">
                      <span class="label">颜色</span>
                      <span class="value">{{ shoe.final_attributes?.color || '未识别' }}</span>
                    </div>
                    <div class="info-item">
                      <span class="label">脏污程度</span>
                      <span class="value">{{ getDirtLevelText(shoe.final_attributes?.dirt_level) }}</span>
                    </div>
                    <div class="info-item full-width" v-if="shoe.final_attributes?.dirt_summary">
                      <span class="label">脏污概述</span>
                      <span class="value">{{ shoe.final_attributes.dirt_summary }}</span>
                    </div>
                  </div>
                </div>

                <div class="action-buttons">
                  <el-button type="primary" @click="viewWashingPlan(shoe)">
                    <el-icon>
                      <Document />
                    </el-icon>
                    查看洗涤方案
                  </el-button>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div v-else class="empty-result">
          <el-icon :size="60">
            <Warning />
          </el-icon>
          <p>未检测到鞋子</p>
          <el-button type="primary" @click="router.push('/upload')">重新上传</el-button>
        </div>
      </div>

      <div v-else class="empty-result">
        <el-icon :size="60">
          <Warning />
        </el-icon>
        <p>未找到识别结果</p>
        <el-button type="primary" @click="router.push('/upload')">重新上传</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, watch, reactive } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useRecognitionStore } from '@/stores/recognition'
import { getDirtLevelText } from '@/constants/options'

const route = useRoute()
const router = useRouter()
const recognitionStore = useRecognitionStore()

const loading = ref(true)
const taskResults = ref(null)
const mainCanvasRef = ref(null)
const originalImage = ref(null)
const showAiResult = reactive({})

const drawBoundingBoxes = async () => {
  if (!mainCanvasRef.value || !taskResults.value || !originalImage.value) return
  
  const canvas = mainCanvasRef.value
  const ctx = canvas.getContext('2d')
  const img = originalImage.value
  
  const maxWidth = 800
  const maxHeight = 600
  let displayWidth = img.naturalWidth
  let displayHeight = img.naturalHeight
  
  if (displayWidth > maxWidth || displayHeight > maxHeight) {
    const ratio = Math.min(maxWidth / displayWidth, maxHeight / displayHeight)
    displayWidth = Math.floor(displayWidth * ratio)
    displayHeight = Math.floor(displayHeight * ratio)
  }
  
  canvas.width = displayWidth
  canvas.height = displayHeight
  
  ctx.drawImage(img, 0, 0, displayWidth, displayHeight)
  
  const scaleX = displayWidth / img.naturalWidth
  const scaleY = displayHeight / img.naturalHeight
  
  const colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
  
  taskResults.value.shoes.forEach((shoe, index) => {
    const bbox = shoe.bbox?.pixels
    if (!bbox || (!bbox.x && !bbox.y)) return
    
    const x = bbox.x * scaleX
    const y = bbox.y * scaleY
    const w = (bbox.w || bbox.width || 0) * scaleX
    const h = (bbox.h || bbox.height || 0) * scaleY
    
    const color = colors[index % colors.length]
    
    ctx.strokeStyle = color
    ctx.lineWidth = 3
    ctx.strokeRect(x, y, w, h)
    
    ctx.fillStyle = color + '33'
    ctx.fillRect(x, y, w, h)
    
    const label = `鞋子 ${shoe.sequence || index + 1}`
    ctx.font = 'bold 14px Arial'
    const textWidth = ctx.measureText(label).width
    
    ctx.fillStyle = color
    ctx.fillRect(x, y - 22, textWidth + 10, 20)
    
    ctx.fillStyle = '#FFFFFF'
    ctx.fillText(label, x + 5, y - 7)
  })
}

const loadAndDrawImage = async () => {
  if (!taskResults.value?.task_info?.original_image?.url) return
  
  const img = new Image()
  img.crossOrigin = 'anonymous'
  img.onload = async () => {
    originalImage.value = img
    await nextTick()
    drawBoundingBoxes()
  }
  img.onerror = () => {
    console.error('图片加载失败')
  }
  img.src = taskResults.value.task_info.original_image.url
}

watch(taskResults, () => {
  if (taskResults.value) {
    nextTick(() => {
      loadAndDrawImage()
    })
  }
}, { deep: true })

const getStatusType = (status) => {
  const typeMap = {
    'pending': 'info',
    'processing': 'warning',
    'completed': 'success',
    'failed': 'danger',
    'cancelled': 'info'
  }
  return typeMap[status] || 'info'
}

const getStatusText = (status) => {
  const textMap = {
    'pending': '等待处理',
    'processing': '处理中',
    'completed': '已完成',
    'failed': '处理失败',
    'cancelled': '已取消'
  }
  return textMap[status] || '未知'
}

const hasUserSupplements = (supplements) => {
  return supplements && (
    supplements.manual_material ||
    supplements.manual_dirt_level ||
    supplements.manual_dirt_desc ||
    supplements.user_notes
  )
}

const toggleAiResult = (index) => {
  showAiResult[index] = !showAiResult[index]
}

const viewWashingPlan = (shoe) => {
  if (shoe.washing_plan?.suggestion_id) {
    router.push(`/advice/${shoe.washing_plan.suggestion_id}`)
  } else {
    ElMessage.warning('暂无洗涤方案')
  }
}

onMounted(async () => {
  const taskId = route.params.taskId
  try {
    const res = await recognitionStore.getTaskResults(taskId)
    taskResults.value = res.data
    if (res.data?.shoes) {
      res.data.shoes.forEach((_, index) => {
        showAiResult[index] = false
      })
    }
  } catch (error) {
    console.error('获取识别结果失败:', error)
    ElMessage.error('获取识别结果失败')
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.result-page {
  padding: 40px 0;
  min-height: calc(100vh - 140px);
}

.page-header {
  text-align: center;
  margin-bottom: 48px;
  position: relative;
}

.back-btn {
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  border-radius: var(--radius-base);
  transition: var(--transition-base);
}

.back-btn:hover {
  transform: translateY(-50%) translateX(-2px);
}

.page-header h1 {
  font-size: 36px;
  font-weight: 700;
  background: linear-gradient(135deg, var(--primary-dark), var(--primary-color), var(--primary-light));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 12px;
  letter-spacing: 1px;
}

.page-header p {
  font-size: 16px;
  color: var(--text-secondary);
}

.loading-container {
  text-align: center;
  padding: 100px 0;
}

.loading-icon {
  color: var(--primary-color);
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }

  to {
    transform: rotate(360deg);
  }
}

.task-info {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 24px;
  padding: 16px 24px;
  background: var(--glass-bg);
  backdrop-filter: var(--blur-glass);
  -webkit-backdrop-filter: var(--blur-glass);
  border-radius: var(--radius-large);
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-card);
}

.processing-time {
  color: var(--text-secondary);
  font-size: 14px;
}

.result-container {
  max-width: 1200px;
  margin: 0 auto;
}

.shoes-container {
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.image-section-full {
  background: var(--glass-bg);
  backdrop-filter: var(--blur-glass);
  -webkit-backdrop-filter: var(--blur-glass);
  border-radius: var(--radius-xl);
  padding: 24px;
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-card);
  margin-bottom: 24px;
  transition: var(--transition-smooth);
}

.image-section-full:hover {
  box-shadow: var(--shadow-card-hover);
}

.image-section-full .image-container {
  display: flex;
  justify-content: center;
  align-items: center;
}

.image-section-full .result-canvas {
  max-width: 100%;
  border-radius: var(--radius-large);
  box-shadow: var(--shadow-base);
}

.shoe-card {
  background: var(--glass-bg);
  backdrop-filter: var(--blur-glass);
  -webkit-backdrop-filter: var(--blur-glass);
  border-radius: var(--radius-xl);
  padding: 32px;
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-card);
  transition: var(--transition-smooth);
  animation: fadeInUp 0.4s ease;
}

.shoe-card:hover {
  box-shadow: var(--shadow-card-hover);
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(16px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.shoe-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 28px;
  padding-bottom: 16px;
  border-bottom: 1px solid var(--border-color-light);
}

.shoe-header h3 {
  font-size: 20px;
  font-weight: 600;
  background: linear-gradient(135deg, var(--primary-dark), var(--primary-color));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin: 0;
}

.result-main {
  display: block;
}

.image-section {
  position: relative;
}

.image-container {
  width: 100%;
  display: flex;
  justify-content: center;
  align-items: center;
}

.result-canvas {
  max-width: 100%;
  border-radius: var(--radius-large);
  box-shadow: var(--shadow-base);
}

.confidence-badge {
  position: absolute;
  top: 15px;
  right: 15px;
  background: var(--primary-gradient);
  color: var(--white);
  padding: 8px 18px;
  border-radius: var(--radius-base);
  font-size: 14px;
  font-weight: 500;
  box-shadow: 0 4px 12px rgba(74, 144, 226, 0.3);
}

.info-section {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.info-card {
  background: var(--primary-gradient-soft);
  padding: 24px;
  border-radius: var(--radius-large);
  border: 1px solid var(--border-color-light);
  transition: var(--transition-smooth);
}

.info-card:hover {
  box-shadow: var(--shadow-light);
}

.info-card h3 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 2px solid var(--primary-lighter);
}

.ai-result-card .card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: pointer;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 2px solid var(--primary-lighter);
  transition: var(--transition-base);
}

.ai-result-card .card-header:hover {
  border-bottom-color: var(--primary-color);
}

.ai-result-card .card-header h3 {
  margin: 0;
  padding: 0;
  border: none;
}

.ai-result-card .info-grid {
  margin-top: 0;
}

.info-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 8px 12px;
  border-radius: var(--radius-small);
  transition: var(--transition-base);
}

.info-item:hover {
  background: rgba(255, 255, 255, 0.6);
}

.info-item.full-width {
  grid-column: 1 / -1;
}

.info-item .label {
  font-size: 12px;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.info-item .value {
  font-size: 15px;
  font-weight: 500;
  color: var(--text-primary);
}

.info-item .confidence {
  font-size: 12px;
  color: var(--primary-light);
}

.action-buttons {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.action-buttons :deep(.el-button--primary) {
  border-radius: var(--radius-large);
  padding: 12px 28px;
  height: auto;
  font-size: 15px;
}

.empty-result {
  text-align: center;
  padding: 100px 0;
  color: var(--text-secondary);
}

.empty-result p {
  margin: 20px 0;
  font-size: 16px;
}

@media (max-width: 768px) {
  .result-main {
    grid-template-columns: 1fr;
  }

  .info-grid {
    grid-template-columns: 1fr;
  }
}
</style>
