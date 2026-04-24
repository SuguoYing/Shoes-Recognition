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
                  <el-option label="真皮" value="真皮" />
                  <el-option label="帆布" value="帆布" />
                  <el-option label="网面" value="网面" />
                  <el-option label="合成革" value="合成革" />
                  <el-option label="绒面/麂皮" value="绒面" />
                  <el-option label="橡胶" value="橡胶" />
                  <el-option label="织物" value="织物" />
                </el-select>
              </el-form-item>

              <el-form-item label="脏污程度">
                <el-select v-model="supplementForm.manual_dirt_level" placeholder="选择脏污程度" clearable>
                  <el-option label="干净" value="clean" />
                  <el-option label="轻微脏污" value="light" />
                  <el-option label="中度脏污" value="medium" />
                  <el-option label="重度脏污" value="heavy" />
                  <el-option label="严重脏污" value="severe" />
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
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useRecognitionStore } from '@/stores/recognition'

const router = useRouter()
const recognitionStore = useRecognitionStore()

const uploadRef = ref(null)
const previewUrl = ref('')
const selectedFile = ref(null)
const uploading = ref(false)
const uploadProgress = ref(0)
const progressText = ref('')
const currentStage = ref('')

const supplementForm = ref({
  manual_material: '',
  manual_dirt_level: '',
  manual_dirt_desc: '',
  user_notes: '',
  detect_brand: true,
  priority: false
})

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
  supplementForm.value = {
    manual_material: '',
    manual_dirt_level: '',
    manual_dirt_desc: '',
    user_notes: '',
    detect_brand: true,
    priority: false
  }
}

const getStageText = (stage) => {
  const stageMap = {
    'upload': '上传图片',
    'yolo_detection': '目标检测',
    'parallel_inference': '并行推理',
    'llm_generation': '生成洗涤方案'
  }
  return stageMap[stage] || stage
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

    uploadProgress.value = 20
    progressText.value = '图片上传成功，正在处理...'

    await recognitionStore.pollTaskStatus(taskId, (statusData) => {
      uploadProgress.value = statusData.progress || uploadProgress.value
      progressText.value = statusData.stage_message || progressText.value
      currentStage.value = statusData.stage || currentStage.value
      
      // 在LLM生成阶段显示更友好的提示
      if (statusData.stage === 'llm_generation') {
        progressText.value = '正在生成洗涤建议，请耐心等待（约需1-2分钟）...'
      }
    })

    uploadProgress.value = 100
    progressText.value = '识别完成'

    setTimeout(() => {
      router.push(`/result/${taskId}`)
    }, 500)
  } catch (error) {
    console.error('识别失败:', error)
    uploadProgress.value = 0
    progressText.value = ''
    
    // 提供更友好的错误提示
    let errorMsg = error.message || '识别失败，请重试'
    if (error.message === '轮询超时') {
      errorMsg = '识别时间过长，请稍后刷新页面查看结果'
    } else if (error.code === 'ECONNABORTED') {
      errorMsg = '请求超时，请检查网络连接后重试'
    }
    
    ElMessage.error(errorMsg)
  } finally {
    uploading.value = false
  }
}
</script>

<style scoped>
.upload-page {
  padding: 40px 0;
  min-height: calc(100vh - 140px);
}

.page-header {
  text-align: center;
  margin-bottom: 40px;
}

.page-header h1 {
  font-size: 32px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 12px;
}

.page-header p {
  font-size: 16px;
  color: var(--text-secondary);
}

.upload-container {
  max-width: 800px;
  margin: 0 auto;
  background: var(--white);
  border-radius: var(--radius-large);
  padding: 40px;
  box-shadow: var(--shadow-light);
}

.upload-dragger {
  width: 100%;
}

.upload-dragger :deep(.el-upload-dragger) {
  width: 100%;
  height: 300px;
  border: 2px dashed var(--primary-lighter);
  background: var(--primary-lightest);
  border-radius: var(--radius-base);
  transition: var(--transition-base);
}

.upload-dragger :deep(.el-upload-dragger:hover) {
  border-color: var(--primary-color);
  background: var(--white);
}

.upload-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
}

.upload-icon {
  color: var(--primary-color);
  margin-bottom: 20px;
}

.upload-title {
  font-size: 18px;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.upload-hint {
  font-size: 14px;
  color: var(--text-secondary);
}

.preview-section {
  margin-top: 30px;
}

.preview-image {
  position: relative;
  text-align: center;
  margin-bottom: 20px;
}

.preview-image img {
  max-width: 100%;
  max-height: 400px;
  border-radius: var(--radius-base);
  box-shadow: var(--shadow-base);
}

.preview-actions {
  margin-top: 15px;
}

.supplement-section {
  background: var(--background-light);
  border-radius: var(--radius-base);
  padding: 25px;
  margin-bottom: 25px;
}

.supplement-section h4 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.supplement-hint {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 20px;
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
  min-width: 200px;
}

.progress-section {
  margin-top: 30px;
  padding: 30px;
  background: var(--background-light);
  border-radius: var(--radius-base);
}

.progress-header {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  margin-bottom: 20px;
  font-size: 16px;
  color: var(--text-primary);
}

.loading-icon {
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

.progress-text {
  text-align: center;
  margin-top: 15px;
  color: var(--text-secondary);
  font-size: 14px;
}

.stage-info {
  text-align: center;
  margin-top: 15px;
}

.tips-section {
  max-width: 800px;
  margin: 40px auto 0;
  padding: 30px;
  background: var(--white);
  border-radius: var(--radius-base);
  box-shadow: var(--shadow-light);
}

.tips-section h3 {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 20px;
  text-align: center;
}

.tips-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.tip-item {
  text-align: center;
  padding: 20px;
  background: var(--background-light);
  border-radius: var(--radius-base);
  color: var(--primary-color);
}

.tip-item p {
  margin-top: 10px;
  font-size: 14px;
  color: var(--text-secondary);
}

@media (max-width: 768px) {
  .tips-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
