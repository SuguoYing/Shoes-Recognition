<template>
  <div class="result-page">
    <div class="container">
      <div class="page-header">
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
          <div v-for="(shoe, index) in taskResults.shoes" :key="shoe.instance_id" class="shoe-card">
            <div class="shoe-header">
              <h3>鞋子 {{ shoe.sequence || index + 1 }}</h3>
              <el-tag v-if="shoe.is_primary" type="success" size="small">主要</el-tag>
            </div>

            <div class="result-main">
              <div class="image-section">
                <img :src="shoe.cropped_image_url || taskResults.task_info?.original_image?.url" alt="识别图片"
                  class="result-image" />
                <div class="confidence-badge" v-if="shoe.ai_recognition?.shoe_type?.confidence">
                  置信度: {{ (shoe.ai_recognition.shoe_type.confidence * 100).toFixed(1) }}%
                </div>
              </div>

              <div class="info-section">
                <div class="info-card">
                  <h3>AI识别结果</h3>
                  <div class="info-grid">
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
                  <el-button @click="openCorrectionDialog(shoe)">
                    <el-icon>
                      <Edit />
                    </el-icon>
                    结果校正
                  </el-button>
                </div>
              </div>
            </div>

            <div v-if="shoe.washing_plan" class="washing-plan-preview">
              <h4>洗涤方案预览</h4>
              <div class="plan-meta">
                <el-tag size="small">难度: {{ getDifficultyText(shoe.washing_plan.difficulty_level) }}</el-tag>
                <el-tag size="small" type="info">预计: {{ shoe.washing_plan.estimated_time }}分钟</el-tag>
              </div>
              <el-button text type="primary" @click="viewWashingPlan(shoe)">查看完整方案 →</el-button>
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

    <el-dialog v-model="showCorrectionDialog" title="结果校正" width="500px">
      <el-form :model="correctionForm" label-width="100px">
        <el-form-item label="纠正字段">
          <el-select v-model="correctionForm.field" placeholder="选择要纠正的字段">
            <el-option label="鞋类类型" value="shoe_type" />
            <el-option label="品牌" value="brand" />
            <el-option label="材质" value="material" />
            <el-option label="颜色" value="color" />
            <el-option label="脏污程度" value="dirt_level" />
          </el-select>
        </el-form-item>
        <el-form-item label="原值">
          <el-input :value="getOriginalValue()" disabled />
        </el-form-item>
        <el-form-item label="正确值">
          <el-input v-model="correctionForm.corrected_value" placeholder="请输入正确的值" />
        </el-form-item>
        <el-form-item label="纠正原因">
          <el-input v-model="correctionForm.reason" type="textarea" :rows="3" placeholder="请说明纠正原因（可选）" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCorrectionDialog = false">取消</el-button>
        <el-button type="primary" @click="submitCorrection">提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useRecognitionStore } from '@/stores/recognition'

const route = useRoute()
const router = useRouter()
const recognitionStore = useRecognitionStore()

const loading = ref(true)
const taskResults = ref(null)
const showCorrectionDialog = ref(false)
const currentShoe = ref(null)
const correctionForm = ref({
  field: '',
  original_value: '',
  corrected_value: '',
  reason: ''
})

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

const getDirtLevelText = (level) => {
  const textMap = {
    'clean': '干净',
    'light': '轻微脏污',
    'medium': '中度脏污',
    'heavy': '重度脏污',
    'severe': '严重脏污'
  }
  return textMap[level] || level || '未评估'
}

const getDifficultyText = (level) => {
  const textMap = {
    'easy': '简单',
    'medium': '中等',
    'hard': '困难',
    'expert': '专业级'
  }
  return textMap[level] || level
}

const hasUserSupplements = (supplements) => {
  return supplements && (
    supplements.manual_material ||
    supplements.manual_dirt_level ||
    supplements.manual_dirt_desc ||
    supplements.user_notes
  )
}

const getOriginalValue = () => {
  if (!currentShoe.value || !correctionForm.value.field) return ''
  const field = correctionForm.value.field
  return currentShoe.value.final_attributes?.[field] ||
    currentShoe.value.ai_recognition?.[field]?.value ||
    ''
}

const openCorrectionDialog = (shoe) => {
  currentShoe.value = shoe
  correctionForm.value = {
    field: '',
    original_value: '',
    corrected_value: '',
    reason: ''
  }
  showCorrectionDialog.value = true
}

const viewWashingPlan = (shoe) => {
  if (shoe.washing_plan?.suggestion_id) {
    router.push(`/advice/${shoe.washing_plan.suggestion_id}`)
  } else {
    ElMessage.warning('暂无洗涤方案')
  }
}

const submitCorrection = async () => {
  if (!correctionForm.value.field || !correctionForm.value.corrected_value) {
    ElMessage.warning('请填写完整信息')
    return
  }

  try {
    await recognitionStore.submitCorrection(currentShoe.value.instance_id, {
      field: correctionForm.value.field,
      original_value: getOriginalValue(),
      corrected_value: correctionForm.value.corrected_value,
      reason: correctionForm.value.reason
    })
    ElMessage.success('感谢您的反馈')
    showCorrectionDialog.value = false
  } catch (error) {
    ElMessage.error('提交失败')
  }
}

onMounted(async () => {
  const taskId = route.params.taskId
  try {
    const res = await recognitionStore.getTaskResults(taskId)
    taskResults.value = res.data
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
  margin-bottom: 20px;
  padding: 15px 20px;
  background: var(--white);
  border-radius: var(--radius-base);
  box-shadow: var(--shadow-light);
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
  gap: 30px;
}

.shoe-card {
  background: var(--white);
  border-radius: var(--radius-large);
  padding: 30px;
  box-shadow: var(--shadow-light);
}

.shoe-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 25px;
  padding-bottom: 15px;
  border-bottom: 1px solid var(--border-color);
}

.shoe-header h3 {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.result-main {
  display: grid;
  grid-template-columns: 1fr 1.5fr;
  gap: 30px;
}

.image-section {
  position: relative;
}

.result-image {
  width: 100%;
  border-radius: var(--radius-large);
  box-shadow: var(--shadow-base);
}

.confidence-badge {
  position: absolute;
  top: 15px;
  right: 15px;
  background: var(--primary-color);
  color: var(--white);
  padding: 8px 16px;
  border-radius: var(--radius-base);
  font-size: 14px;
  font-weight: 500;
}

.info-section {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.info-card {
  background: var(--background-light);
  padding: 20px;
  border-radius: var(--radius-base);
}

.info-card h3 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 15px;
  padding-bottom: 10px;
  border-bottom: 2px solid var(--primary-lightest);
}

.info-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 15px;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.info-item.full-width {
  grid-column: 1 / -1;
}

.info-item .label {
  font-size: 12px;
  color: var(--text-secondary);
}

.info-item .value {
  font-size: 15px;
  font-weight: 500;
  color: var(--text-primary);
}

.info-item .confidence {
  font-size: 12px;
  color: var(--text-secondary);
}

.action-buttons {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.washing-plan-preview {
  margin-top: 25px;
  padding: 20px;
  background: var(--primary-lightest);
  border-radius: var(--radius-base);
}

.washing-plan-preview h4 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 12px;
}

.plan-meta {
  display: flex;
  gap: 10px;
  margin-bottom: 12px;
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
