<template>
  <div class="models-page">
    <div class="page-header">
      <h2>模型管理</h2>
      <el-button type="primary" @click="showUploadDialog = true">
        <el-icon>
          <Upload />
        </el-icon>
        上传模型
      </el-button>
    </div>

    <div class="models-grid">
      <div v-for="model in models" :key="model.model_id" class="model-card">
        <div class="model-header">
          <div class="model-icon" :style="{ background: getModelColor(model.model_type) }">
            <el-icon :size="24">
              <component :is="getModelIcon(model.model_type)" />
            </el-icon>
          </div>
          <div class="model-title">
            <h3>{{ model.name }}</h3>
            <el-tag v-if="model.is_default" type="success" size="small">默认</el-tag>
          </div>
        </div>

        <div class="model-body">
          <div class="model-info">
            <div class="info-item">
              <span class="info-label">类型</span>
              <span class="info-value">{{ getModelTypeText(model.model_type) }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">版本</span>
              <span class="info-value">{{ model.version }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">准确率</span>
              <span class="info-value">{{ model.accuracy ? (model.accuracy * 100).toFixed(1) + '%' : '-' }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">推理次数</span>
              <span class="info-value">{{ model.total_inferences?.toLocaleString() || 0 }}</span>
            </div>
          </div>

          <div class="model-stats" v-if="model.accuracy">
            <el-progress :percentage="model.accuracy * 100" :stroke-width="8" :color="getModelColor(model.model_type)"
              :show-text="false" />
            <span class="accuracy-text">准确率 {{ (model.accuracy * 100).toFixed(1) }}%</span>
          </div>
        </div>

        <div class="model-footer">
          <el-button v-if="!model.is_default" type="primary" size="small" @click="setDefaultModel(model.model_id)">
            设为默认
          </el-button>
          <el-button v-else type="info" size="small" disabled>
            当前默认
          </el-button>
          <el-button type="primary" size="small" text @click="showAccuracyDetail(model)">
            查看详情
          </el-button>
          <el-button v-if="!model.is_default" type="danger" size="small" text @click="deleteModel(model.model_id)">
            删除
          </el-button>
        </div>

        <div class="model-time">
          创建于 {{ formatDate(model.created_at) }}
        </div>
      </div>
    </div>

    <div class="no-data" v-if="!loading && models.length === 0">
      <el-empty description="暂无模型数据" />
    </div>

    <el-dialog v-model="showUploadDialog" title="上传模型" width="500px">
      <el-form :model="uploadForm" label-width="100px" :rules="uploadRules" ref="uploadFormRef">
        <el-form-item label="模型名称" prop="name">
          <el-input v-model="uploadForm.name" placeholder="请输入模型名称" />
        </el-form-item>
        <el-form-item label="模型类型" prop="model_type">
          <el-select v-model="uploadForm.model_type" placeholder="请选择模型类型" style="width: 100%">
            <el-option label="YOLO检测" value="yolo" />
            <el-option label="分类器" value="classifier" />
            <el-option label="品牌识别" value="brand" />
            <el-option label="材质识别" value="material" />
            <el-option label="颜色识别" value="color" />
            <el-option label="大模型" value="llm" />
          </el-select>
        </el-form-item>
        <el-form-item label="版本号" prop="version">
          <el-input v-model="uploadForm.version" placeholder="如：v1.0.0" />
        </el-form-item>
        <el-form-item label="模型文件" prop="file">
          <el-upload ref="uploadRef" :auto-upload="false" :limit="1" :on-change="handleFileChange"
            :on-remove="handleFileRemove" accept=".pt,.pth,.onnx,.h5,.pb" drag>
            <el-icon class="el-icon--upload">
              <UploadFilled />
            </el-icon>
            <div class="el-upload__text">
              将模型文件拖到此处，或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                支持 .pt, .pth, .onnx, .h5, .pb 格式，最大 500MB
              </div>
            </template>
          </el-upload>
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="uploadForm.description" type="textarea" :rows="3" placeholder="模型描述（可选）" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showUploadDialog = false">取消</el-button>
        <el-button type="primary" @click="uploadModel" :loading="uploading">上传</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showAccuracyDialog" title="模型准确率详情" width="700px">
      <div class="accuracy-detail" v-if="currentModel">
        <div class="detail-header">
          <h3>{{ currentModel.name }}</h3>
          <el-tag>{{ getModelTypeText(currentModel.model_type) }}</el-tag>
        </div>

        <div class="overall-accuracy">
          <div class="accuracy-value">{{ (accuracyData.overall_accuracy * 100).toFixed(1) }}%</div>
          <div class="accuracy-label">总体准确率</div>
          <div class="sample-count">样本数: {{ accuracyData.total_samples?.toLocaleString() || 0 }}</div>
        </div>

        <div class="accuracy-chart" v-if="accuracyData.by_brand && accuracyData.by_brand.length > 0">
          <h4>各品牌准确率</h4>
          <el-table :data="accuracyData.by_brand" style="width: 100%" max-height="300">
            <el-table-column prop="brand" label="品牌" />
            <el-table-column prop="accuracy" label="准确率">
              <template #default="{ row }">
                <el-progress :percentage="row.accuracy * 100" :stroke-width="10" :show-text="false" />
                <span>{{ (row.accuracy * 100).toFixed(1) }}%</span>
              </template>
            </el-table-column>
            <el-table-column prop="samples" label="样本数" width="100" />
          </el-table>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminApi } from '@/api/admin'

const models = ref([])
const loading = ref(false)
const showUploadDialog = ref(false)
const showAccuracyDialog = ref(false)
const currentModel = ref(null)
const accuracyData = ref({
  overall_accuracy: 0,
  total_samples: 0,
  by_brand: []
})
const uploading = ref(false)
const uploadRef = ref(null)
const uploadFormRef = ref(null)

const uploadForm = ref({
  name: '',
  model_type: '',
  version: '',
  description: '',
  file: null
})

const uploadRules = {
  name: [{ required: true, message: '请输入模型名称', trigger: 'blur' }],
  model_type: [{ required: true, message: '请选择模型类型', trigger: 'change' }],
  version: [{ required: true, message: '请输入版本号', trigger: 'blur' }]
}

onMounted(async () => {
  await loadModels()
})

const loadModels = async () => {
  loading.value = true
  try {
    const res = await adminApi.getModels()
    models.value = res.data || []
  } catch (error) {
    ElMessage.error('加载模型列表失败')
  } finally {
    loading.value = false
  }
}

const handleFileChange = (file) => {
  uploadForm.value.file = file.raw
}

const handleFileRemove = () => {
  uploadForm.value.file = null
}

const uploadModel = async () => {
  try {
    await uploadFormRef.value?.validate()

    if (!uploadForm.value.file) {
      ElMessage.warning('请选择模型文件')
      return
    }

    uploading.value = true
    const formData = new FormData()
    formData.append('model_file', uploadForm.value.file)
    formData.append('model_type', uploadForm.value.model_type)
    formData.append('version', uploadForm.value.version)
    formData.append('description', uploadForm.value.description)

    await adminApi.uploadModel(formData)
    ElMessage.success('模型上传成功')
    showUploadDialog.value = false
    resetUploadForm()
    await loadModels()
  } catch (error) {
    if (error !== false) {
      ElMessage.error('模型上传失败')
    }
  } finally {
    uploading.value = false
  }
}

const setDefaultModel = async (modelId) => {
  try {
    await adminApi.setDefaultModel(modelId)
    ElMessage.success('已设为默认模型')
    await loadModels()
  } catch (error) {
    ElMessage.error('设置失败')
  }
}

const deleteModel = async (modelId) => {
  try {
    await ElMessageBox.confirm('确定要删除此模型吗？删除后无法恢复。', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await adminApi.deleteModel(modelId)
    ElMessage.success('删除成功')
    await loadModels()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const showAccuracyDetail = async (model) => {
  currentModel.value = model
  showAccuracyDialog.value = true

  try {
    const res = await adminApi.getModelAccuracy(model.model_type, {})
    accuracyData.value = res.data || {
      overall_accuracy: model.accuracy || 0,
      total_samples: model.total_inferences || 0,
      by_brand: []
    }
  } catch (error) {
    accuracyData.value = {
      overall_accuracy: model.accuracy || 0,
      total_samples: model.total_inferences || 0,
      by_brand: []
    }
  }
}

const resetUploadForm = () => {
  uploadForm.value = {
    name: '',
    model_type: '',
    version: '',
    description: '',
    file: null
  }
  uploadRef.value?.clearFiles()
}

const getModelTypeText = (type) => {
  const typeMap = {
    'yolo': 'YOLO检测',
    'classifier': '分类器',
    'brand': '品牌识别',
    'material': '材质识别',
    'color': '颜色识别',
    'llm': '大模型'
  }
  return typeMap[type] || type
}

const getModelIcon = (type) => {
  const iconMap = {
    'yolo': 'Aim',
    'classifier': 'Grid',
    'brand': 'PriceTag',
    'material': 'Box',
    'color': 'Brush',
    'llm': 'ChatDotRound'
  }
  return iconMap[type] || 'Document'
}

const getModelColor = (type) => {
  const colorMap = {
    'yolo': '#4A90E2',
    'classifier': '#52c41a',
    'brand': '#fa8c16',
    'material': '#9c27b0',
    'color': '#eb2f96',
    'llm': '#722ed1'
  }
  return colorMap[type] || '#4A90E2'
}

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return d.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit'
  })
}
</script>

<style scoped>
.models-page {
  background: var(--white);
  padding: 25px;
  border-radius: var(--radius-base);
  box-shadow: var(--shadow-light);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 25px;
}

.page-header h2 {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
}

.models-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 20px;
}

.model-card {
  background: var(--background-light);
  border-radius: var(--radius-base);
  padding: 20px;
  transition: var(--transition-base);
  border: 1px solid transparent;
}

.model-card:hover {
  border-color: var(--primary-color);
  box-shadow: var(--shadow-base);
}

.model-header {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 20px;
}

.model-icon {
  width: 50px;
  height: 50px;
  border-radius: var(--radius-base);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.model-title {
  flex: 1;
}

.model-title h3 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 5px 0;
}

.model-body {
  margin-bottom: 15px;
}

.model-info {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-bottom: 15px;
}

.info-item {
  display: flex;
  flex-direction: column;
}

.info-label {
  font-size: 12px;
  color: var(--text-secondary);
  margin-bottom: 4px;
}

.info-value {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
}

.model-stats {
  margin-top: 10px;
}

.accuracy-text {
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 5px;
  display: block;
}

.model-footer {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.model-time {
  font-size: 12px;
  color: var(--text-placeholder);
  margin-top: 15px;
}

.no-data {
  padding: 50px 0;
}

.accuracy-detail {
  padding: 10px 0;
}

.detail-header {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 25px;
}

.detail-header h3 {
  font-size: 18px;
  font-weight: 600;
  margin: 0;
}

.overall-accuracy {
  text-align: center;
  padding: 30px;
  background: var(--background-light);
  border-radius: var(--radius-base);
  margin-bottom: 25px;
}

.accuracy-value {
  font-size: 48px;
  font-weight: 700;
  color: var(--primary-color);
}

.accuracy-label {
  font-size: 14px;
  color: var(--text-secondary);
  margin-top: 5px;
}

.sample-count {
  font-size: 12px;
  color: var(--text-placeholder);
  margin-top: 10px;
}

.accuracy-chart h4 {
  font-size: 15px;
  font-weight: 600;
  margin: 0 0 15px 0;
}
</style>
