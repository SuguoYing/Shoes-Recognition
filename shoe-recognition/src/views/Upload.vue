<template>
  <div class="upload-page">
    <div class="container">
      <div class="page-header">
        <h1>图像识别</h1>
        <p>上传鞋子照片，AI自动识别类型、材质和脏污程度</p>
      </div>

      <div class="upload-container">
        <el-upload v-if="!previewUrl" ref="uploadRef" class="upload-dragger" drag :auto-upload="false"
          :on-change="handleFileChange" :show-file-list="false" accept="image/*">
          <div class="upload-content">
            <el-icon class="upload-icon" :size="60">
              <Upload />
            </el-icon>
            <div class="upload-text">
              <p class="upload-title">拖拽图片到此处或点击上传</p>
              <p class="upload-hint">支持 JPG、PNG、WEBP 格式，最大 10MB</p>
            </div>
          </div>
        </el-upload>

        <div v-if="previewUrl && !uploading" class="preview-section">
          <div class="preview-image">
            <img :src="previewUrl" alt="预览" />
            <div class="preview-actions">
              <el-button @click="clearUpload">重新上传</el-button>
            </div>
          </div>

          <div class="supplement-section">
            <h4>补充信息（可选）</h4>
            <p class="supplement-hint">提供更多信息可获得更准确的洗涤建议</p>

            <el-form :model="supplementForm" label-width="100px" class="supplement-form">
              <el-form-item label="材质">
                <el-select v-model="supplementForm.manual_material" placeholder="选择或输入材质" clearable allow-create
                  filterable>
                  <el-option 
                    v-for="item in MATERIAL_OPTIONS" 
                    :key="item.value"
                    :label="item.label" 
                    :value="item.value" 
                  />
                </el-select>
              </el-form-item>

              <el-form-item label="脏污程度">
                <el-select v-model="supplementForm.manual_dirt_level" placeholder="选择脏污程度" clearable>
                  <el-option 
                    v-for="item in DIRT_LEVEL_OPTIONS" 
                    :key="item.value"
                    :label="item.label" 
                    :value="item.value" 
                  />
                </el-select>
              </el-form-item>

              <el-form-item label="脏污描述">
                <el-input v-model="supplementForm.manual_dirt_desc" type="textarea" :rows="2"
                  placeholder="描述脏污情况，如：鞋头有泥渍，鞋侧有划痕" />
              </el-form-item>

              <el-form-item label="备注">
                <el-input v-model="supplementForm.user_notes" type="textarea" :rows="2"
                  placeholder="其他说明，如：限量版，请特别小心" />
              </el-form-item>

              <el-form-item label="识别选项">
                <div class="option-checkboxes">
                  <el-checkbox v-model="supplementForm.detect_brand">识别品牌</el-checkbox>
                </div>
              </el-form-item>
            </el-form>
          </div>

          <div class="upload-actions">
            <el-button type="primary" size="large" :loading="uploading" @click="submitUpload">
              <el-icon v-if="!uploading">
                <Check />
              </el-icon>
              {{ uploading ? '识别中...' : '开始识别' }}
            </el-button>
          </div>
        </div>

        <div v-if="uploading" class="progress-section">
          <div class="progress-header">
            <el-icon class="loading-icon" :size="24">
              <Loading />
            </el-icon>
            <span>正在处理中...</span>
          </div>
          <el-progress :percentage="uploadProgress" :status="uploadProgress === 100 ? 'success' : ''" />
          <p class="progress-text">{{ progressText }}</p>
          <div v-if="currentStage" class="stage-info">
            <el-tag type="info">{{ getStageText(currentStage) }}</el-tag>
          </div>
        </div>
      </div>

      <div class="tips-section">
        <h3>拍摄建议</h3>
        <div class="tips-grid">
          <div class="tip-item">
            <el-icon :size="24">
              <Camera />
            </el-icon>
            <p>光线充足，避免阴天</p>
          </div>
          <div class="tip-item">
            <el-icon :size="24">
              <View />
            </el-icon>
            <p>拍摄角度正面清晰</p>
          </div>
          <div class="tip-item">
            <el-icon :size="24">
              <Picture />
            </el-icon>
            <p>鞋子完整入镜</p>
          </div>
          <div class="tip-item">
            <el-icon :size="24">
              <ZoomIn />
            </el-icon>
            <p>避免模糊抖动</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useRecognitionStore } from '@/stores/recognition'
import { 
  MATERIAL_OPTIONS, 
  DIRT_LEVEL_OPTIONS, 
  STAGE_TEXT_MAP,
  DEFAULT_SUPPLEMENT_FORM,
  getStageText 
} from '@/constants/options'

const router = useRouter()
const recognitionStore = useRecognitionStore()

const uploadRef = ref(null)
const previewUrl = ref('')
const selectedFile = ref(null)
const uploading = ref(false)
const uploadProgress = ref(0)
const progressText = ref('')
const currentStage = ref('')
let eventSourceController = null

const supplementForm = ref({ ...DEFAULT_SUPPLEMENT_FORM })

const handleFileChange = (file) => {
  const isImage = file.raw.type.startsWith('image/')
  const isLt10M = file.raw.size / 1024 / 1024 < 10

  if (!isImage) {
    ElMessage.error('只能上传图片文件')
    return
  }
  if (!isLt10M) {
    ElMessage.error('图片大小不能超过 10MB')
    return
  }

  selectedFile.value = file.raw
  previewUrl.value = URL.createObjectURL(file.raw)
}

const clearUpload = () => {
  previewUrl.value = ''
  selectedFile.value = null
  uploadProgress.value = 0
  progressText.value = ''
  currentStage.value = ''
  supplementForm.value = { ...DEFAULT_SUPPLEMENT_FORM }
  if (eventSourceController) {
    eventSourceController.abort()
    eventSourceController = null
  }
}

const connectSSE = async (taskId) => {
  const accessToken = localStorage.getItem('accessToken')
  const baseURL = import.meta.env.VITE_API_BASE_URL || '/api'
  const sseUrl = `${baseURL}/detection/tasks/${taskId}/stream`
  
  eventSourceController = new AbortController()
  
  try {
    const response = await fetch(sseUrl, {
      method: 'GET',
      headers: {
        'Authorization': `Bearer ${accessToken}`,
        'Accept': 'text/event-stream',
        'Cache-Control': 'no-cache'
      },
      signal: eventSourceController.signal
    })
    
    if (!response.ok) {
      throw new Error(`SSE连接失败: ${response.status}`)
    }
    
    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''
    
    while (true) {
      const { done, value } = await reader.read()
      
      if (done) {
        break
      }
      
      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() || ''
      
      let eventType = 'message'
      let eventData = ''
      
      for (const line of lines) {
        if (line.startsWith('event: ')) {
          eventType = line.slice(7).trim()
        } else if (line.startsWith('data: ')) {
          eventData = line.slice(6).trim()
        } else if (line === '' && eventData) {
          try {
            const data = JSON.parse(eventData)
            handleSSEEvent(eventType, data)
          } catch (e) {
            console.warn('SSE数据解析失败:', e)
          }
          eventType = 'message'
          eventData = ''
        }
      }
    }
  } catch (error) {
    if (error.name === 'AbortError') {
      console.log('SSE连接已关闭')
    } else {
      throw error
    }
  }
}

const handleSSEEvent = (eventType, data) => {
  console.log('SSE事件:', eventType, data)
  
  if (eventType === 'progress') {
    if (data.progress !== undefined && data.progress !== null) {
      uploadProgress.value = Math.max(uploadProgress.value, data.progress)
    }
    if (data.message) {
      progressText.value = data.message
    }
    if (data.stage) {
      currentStage.value = data.stage
    }
  } else if (eventType === 'complete') {
    uploadProgress.value = 100
    progressText.value = data.message || '处理完成'
    currentStage.value = 'completed'
  } else if (eventType === 'error') {
    throw new Error(data.message || '处理失败')
  } else if (eventType === 'heartbeat') {
    // 心跳事件，忽略
  }
}

const submitUpload = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请先选择图片')
    return
  }

  uploading.value = true
  uploadProgress.value = 0
  progressText.value = '正在上传图片...'
  currentStage.value = 'upload'

  try {
    const submitData = {
      image: selectedFile.value
    }

    if (supplementForm.value.manual_material) {
      submitData.manual_material = supplementForm.value.manual_material
    }
    if (supplementForm.value.manual_dirt_level) {
      submitData.manual_dirt_level = supplementForm.value.manual_dirt_level
    }
    if (supplementForm.value.manual_dirt_desc) {
      submitData.manual_dirt_desc = supplementForm.value.manual_dirt_desc
    }
    if (supplementForm.value.user_notes) {
      submitData.user_notes = supplementForm.value.user_notes
    }
    submitData.detect_brand = supplementForm.value.detect_brand
    submitData.priority = supplementForm.value.priority

    const res = await recognitionStore.submitTask(submitData)

    const taskId = res.data?.task_id || res.data?.id

    if (!taskId) {
      throw new Error('未获取到任务ID')
    }

    uploadProgress.value = 10
    progressText.value = '图片上传成功，正在处理...'

    await connectSSE(taskId)

    uploadProgress.value = 100
    progressText.value = '识别完成'

    setTimeout(() => {
      router.push(`/result/${taskId}`)
    }, 500)
  } catch (error) {
    console.error('识别失败:', error)
    uploadProgress.value = 0
    progressText.value = ''
    
    let errorMsg = error.message || '识别失败，请重试'
    if (error.message === '轮询超时') {
      errorMsg = '识别时间过长，请稍后刷新页面查看结果'
    } else if (error.code === 'ECONNABORTED') {
      errorMsg = '请求超时，请检查网络连接后重试'
    }
    
    ElMessage.error(errorMsg)
  } finally {
    uploading.value = false
    if (eventSourceController) {
      eventSourceController.abort()
      eventSourceController = null
    }
  }
}

onUnmounted(() => {
  if (eventSourceController) {
    eventSourceController.abort()
    eventSourceController = null
  }
})
</script>

<style scoped>
.upload-page {
  padding: 40px 0;
  min-height: calc(100vh - 140px);
}

.page-header {
  text-align: center;
  margin-bottom: 48px;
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

.upload-container {
  max-width: 800px;
  margin: 0 auto;
  background: var(--glass-bg);
  backdrop-filter: var(--blur-glass);
  -webkit-backdrop-filter: var(--blur-glass);
  border-radius: var(--radius-xl);
  padding: 40px;
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-card);
  transition: var(--transition-smooth);
}

.upload-container:hover {
  box-shadow: var(--shadow-card-hover);
}

.upload-dragger {
  width: 100%;
}

.upload-dragger :deep(.el-upload-dragger) {
  width: 100%;
  height: 300px;
  border: 2px dashed var(--primary-lighter);
  background: var(--primary-gradient-soft);
  border-radius: var(--radius-large);
  transition: var(--transition-smooth);
  position: relative;
  overflow: hidden;
}

.upload-dragger :deep(.el-upload-dragger::before) {
  content: '';
  position: absolute;
  inset: 0;
  background: radial-gradient(circle at 50% 50%, rgba(74, 144, 226, 0.03) 0%, transparent 70%);
}

.upload-dragger :deep(.el-upload-dragger:hover) {
  border-color: var(--primary-color);
  background: rgba(255, 255, 255, 0.9);
  transform: scale(1.01);
  box-shadow: var(--shadow-glow);
}

.upload-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  position: relative;
  z-index: 1;
}

.upload-icon {
  color: var(--primary-color);
  margin-bottom: 20px;
  filter: drop-shadow(0 4px 8px rgba(74, 144, 226, 0.2));
  transition: var(--transition-base);
}

.upload-dragger :deep(.el-upload-dragger:hover) .upload-icon {
  transform: translateY(-4px);
}

.upload-title {
  font-size: 18px;
  color: var(--text-primary);
  margin-bottom: 8px;
  font-weight: 500;
}

.upload-hint {
  font-size: 14px;
  color: var(--text-secondary);
}

.preview-section {
  margin-top: 30px;
  animation: fadeInUp 0.4s ease;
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

.preview-image {
  position: relative;
  text-align: center;
  margin-bottom: 24px;
}

.preview-image img {
  max-width: 100%;
  max-height: 400px;
  border-radius: var(--radius-large);
  box-shadow: var(--shadow-card);
  transition: var(--transition-smooth);
}

.preview-image img:hover {
  box-shadow: var(--shadow-card-hover);
  transform: scale(1.01);
}

.preview-actions {
  margin-top: 16px;
}

.supplement-section {
  background: var(--primary-gradient-soft);
  border-radius: var(--radius-large);
  padding: 28px;
  margin-bottom: 28px;
  border: 1px solid var(--border-color-light);
}

.supplement-section h4 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 6px;
}

.supplement-hint {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 22px;
}

.supplement-form {
  max-width: 100%;
}

.supplement-form :deep(.el-form-item) {
  margin-bottom: 18px;
}

.supplement-form :deep(.el-form-item__label) {
  font-weight: 500;
}

.supplement-form :deep(.el-select),
.supplement-form :deep(.el-input) {
  width: 100%;
}

.option-checkboxes {
  display: flex;
  gap: 20px;
}

.upload-actions {
  text-align: center;
}

.upload-actions .el-button {
  min-width: 220px;
  height: 44px;
  font-size: 15px;
  border-radius: var(--radius-large);
  background: var(--primary-gradient);
  border: none;
  box-shadow: 0 4px 16px rgba(74, 144, 226, 0.35);
  transition: var(--transition-base);
}

.upload-actions .el-button:hover {
  background: var(--primary-gradient-hover);
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(74, 144, 226, 0.45);
}

.upload-actions .el-button:active {
  transform: translateY(0);
}

.progress-section {
  margin-top: 30px;
  padding: 36px;
  background: var(--primary-gradient-soft);
  border-radius: var(--radius-large);
  border: 1px solid var(--border-color-light);
  animation: fadeInUp 0.4s ease;
}

.progress-header {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  margin-bottom: 24px;
  font-size: 16px;
  color: var(--text-primary);
  font-weight: 500;
}

.loading-icon {
  animation: spin 1s linear infinite;
  color: var(--primary-color);
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }

  to {
    transform: rotate(360deg);
  }
}

.progress-text {
  text-align: center;
  margin-top: 16px;
  color: var(--text-secondary);
  font-size: 14px;
}

.stage-info {
  text-align: center;
  margin-top: 16px;
}

.stage-info :deep(.el-tag) {
  background: var(--primary-gradient-soft);
  border: 1px solid var(--primary-lighter);
  color: var(--primary-color);
}

.tips-section {
  max-width: 800px;
  margin: 48px auto 0;
  padding: 32px;
  background: var(--glass-bg);
  backdrop-filter: var(--blur-glass);
  -webkit-backdrop-filter: var(--blur-glass);
  border-radius: var(--radius-xl);
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-card);
}

.tips-section h3 {
  font-size: 18px;
  font-weight: 600;
  background: linear-gradient(135deg, var(--primary-dark), var(--primary-color));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 24px;
  text-align: center;
}

.tips-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.tip-item {
  text-align: center;
  padding: 24px 16px;
  background: var(--white);
  border-radius: var(--radius-large);
  color: var(--primary-color);
  box-shadow: var(--shadow-light);
  transition: var(--transition-smooth);
  border: 1px solid var(--border-color-light);
}

.tip-item:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-card-hover);
}

.tip-item :deep(.el-icon) {
  filter: drop-shadow(0 2px 4px rgba(74, 144, 226, 0.2));
}

.tip-item p {
  margin-top: 12px;
  font-size: 13px;
  color: var(--text-regular);
  font-weight: 500;
}

@media (max-width: 768px) {
  .tips-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
