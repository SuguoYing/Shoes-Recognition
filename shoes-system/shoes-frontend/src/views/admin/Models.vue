<template>
  <div class="models-page">
    <div class="page-header">
      <h2>模型管理</h2>
      <div class="header-actions">
        <el-select v-model="filterType" placeholder="筛选板块" clearable style="width: 160px" @change="handleFilter">
          <el-option v-for="section in modelSections" :key="section.type" :label="section.title" :value="section.type" />
        </el-select>
        <el-button type="primary" @click="showUploadDialog = true">
          <el-icon><Upload /></el-icon>
          上传模型
        </el-button>
      </div>
    </div>

    <div v-for="section in filteredSections" :key="section.type" class="model-section">
      <div class="section-header" @click="toggleSection(section.type)">
        <div class="section-left">
          <div class="section-icon" :style="{ background: section.color }">
            <el-icon :size="20"><component :is="section.icon" /></el-icon>
          </div>
          <div class="section-info">
            <h3>{{ section.title }}</h3>
            <p>{{ section.description }}</p>
          </div>
        </div>
        <div class="section-right">
          <el-tag v-if="section.currentModel" type="success" size="small">
            当前: {{ section.currentModel.name }} {{ section.currentModel.version }}
          </el-tag>
          <el-tag v-else type="info" size="small">未配置</el-tag>
          <el-icon class="collapse-icon" :class="{ expanded: expandedSections[section.type] }">
            <ArrowDown />
          </el-icon>
        </div>
      </div>

      <div v-show="expandedSections[section.type]" class="section-content">
        <div class="config-card" v-if="section.config">
          <div class="config-header">
            <el-icon :size="16"><Setting /></el-icon>
            <span>运行配置</span>
          </div>
          <div class="config-items">
            <div class="config-item" v-for="(value, key) in section.config" :key="key">
              <span class="config-key">{{ key }}</span>
              <span class="config-value">{{ value }}</span>
            </div>
          </div>
        </div>

        <div class="models-list">
          <div v-for="model in getSectionModels(section.type)" :key="model.model_id"
            class="model-item" :class="{ 'is-default': model.is_default, 'is-inactive': !model.is_active }">
            <div class="model-main">
              <div class="model-status">
                <span v-if="model.is_default" class="status-dot default"></span>
                <span v-else-if="model.is_active" class="status-dot active"></span>
                <span v-else class="status-dot inactive"></span>
              </div>
              <div class="model-info">
                <div class="model-name-row">
                  <span class="model-name">{{ model.name }}</span>
                  <el-tag v-if="model.is_default" type="success" size="small">默认</el-tag>
                  <el-tag v-if="!model.is_active" type="info" size="small">已停用</el-tag>
                </div>
                <div class="model-meta">
                  <span>版本: {{ model.version }}</span>
                  <span v-if="model.accuracy">准确率: {{ (model.accuracy * 100).toFixed(1) }}%</span>
                  <span>推理: {{ model.total_inferences?.toLocaleString() || 0 }}次</span>
                  <span>{{ formatDate(model.created_at) }}</span>
                </div>
                <div class="model-desc" v-if="model.description">{{ model.description }}</div>
              </div>
            </div>
            <div class="model-actions">
              <el-button v-if="!model.is_default && model.is_active" type="primary" size="small"
                @click="setDefaultModel(model.model_id)">
                设为默认
              </el-button>
              <el-button type="primary" size="small" text @click="showAccuracyDetail(model)">
                详情
              </el-button>
              <el-button v-if="!model.is_default" :type="model.is_active ? 'warning' : 'success'" size="small" text
                @click="toggleModelStatus(model)">
                {{ model.is_active ? '停用' : '启用' }}
              </el-button>
              <el-button v-if="!model.is_default" type="danger" size="small" text @click="deleteModel(model.model_id)">
                删除
              </el-button>
            </div>
          </div>

          <div v-if="getSectionModels(section.type).length === 0" class="empty-section">
            <el-icon :size="32" color="var(--text-placeholder)"><Document /></el-icon>
            <p>该板块暂无注册模型</p>
          </div>
        </div>
      </div>
    </div>

    <div class="no-data" v-if="filteredSections.length === 0">
      <el-empty description="暂无模型数据" />
    </div>

    <el-dialog v-model="showUploadDialog" title="上传模型" width="520px">
      <el-form :model="uploadForm" label-width="100px" :rules="uploadRules" ref="uploadFormRef">
        <el-form-item label="模型名称" prop="name">
          <el-input v-model="uploadForm.name" placeholder="请输入模型名称" />
        </el-form-item>
        <el-form-item label="模型板块" prop="model_type">
          <el-select v-model="uploadForm.model_type" placeholder="请选择模型板块" style="width: 100%">
            <el-option v-for="section in modelSections" :key="section.type" :label="section.title"
              :value="section.type" />
          </el-select>
        </el-form-item>
        <el-form-item label="版本号" prop="version">
          <el-input v-model="uploadForm.version" placeholder="如：v1.0.0" />
        </el-form-item>
        <el-form-item label="模型文件" prop="file">
          <el-upload ref="uploadRef" :auto-upload="false" :limit="1" :on-change="handleFileChange"
            :on-remove="handleFileRemove" accept=".pt,.pth,.onnx,.h5,.pb,.pkl" drag>
            <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
            <div class="el-upload__text">将模型文件拖到此处，或<em>点击上传</em></div>
            <template #tip>
              <div class="el-upload__tip">支持 .pt, .pth, .onnx, .h5, .pb, .pkl 格式，最大 500MB</div>
            </template>
          </el-upload>
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="uploadForm.description" type="textarea" :rows="3" placeholder="模型描述（可选）" />
        </el-form-item>
        <el-form-item label="设为默认">
          <el-switch v-model="uploadForm.is_default" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showUploadDialog = false">取消</el-button>
        <el-button type="primary" @click="uploadModel" :loading="uploading">上传</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showAccuracyDialog" title="模型详情" width="700px">
      <div class="accuracy-detail" v-if="currentModel">
        <div class="detail-header">
          <div class="detail-icon" :style="{ background: getModelColor(currentModel.model_type) }">
            <el-icon :size="24"><component :is="getModelIcon(currentModel.model_type)" /></el-icon>
          </div>
          <div class="detail-title">
            <h3>{{ currentModel.name }}</h3>
            <div class="detail-tags">
              <el-tag size="small">{{ getModelTypeText(currentModel.model_type) }}</el-tag>
              <el-tag size="small" type="info">{{ currentModel.version }}</el-tag>
              <el-tag v-if="currentModel.is_default" size="small" type="success">默认</el-tag>
            </div>
          </div>
        </div>

        <div class="detail-stats">
          <div class="detail-stat-item">
            <div class="detail-stat-value">{{ currentModel.accuracy ? (currentModel.accuracy * 100).toFixed(1) + '%' : '-' }}</div>
            <div class="detail-stat-label">准确率</div>
          </div>
          <div class="detail-stat-item">
            <div class="detail-stat-value">{{ currentModel.total_inferences?.toLocaleString() || 0 }}</div>
            <div class="detail-stat-label">推理次数</div>
          </div>
          <div class="detail-stat-item">
            <div class="detail-stat-value">{{ formatDate(currentModel.created_at) }}</div>
            <div class="detail-stat-label">创建时间</div>
          </div>
        </div>

        <div v-if="currentModel.description" class="detail-desc">
          <h4>描述</h4>
          <p>{{ currentModel.description }}</p>
        </div>

        <div class="accuracy-chart" v-if="accuracyData.total_samples > 0">
          <h4>准确率统计</h4>
          <div class="overall-accuracy">
            <el-progress type="dashboard" :percentage="Math.round(accuracyData.overall_accuracy * 100)"
              :width="120" :color="getModelColor(currentModel.model_type)">
              <template #default="{ percentage }">
                <div class="dashboard-value">{{ percentage }}%</div>
                <div class="dashboard-label">总体准确率</div>
              </template>
            </el-progress>
            <div class="accuracy-meta">
              <span>样本数: {{ accuracyData.total_samples?.toLocaleString() || 0 }}</span>
              <span>纠正数: {{ accuracyData.total_corrections || 0 }}</span>
            </div>
          </div>

          <div v-if="accuracyData.by_category && accuracyData.by_category.length > 0" class="category-accuracy">
            <h5>分类准确率</h5>
            <div v-for="item in accuracyData.by_category" :key="item.category" class="category-item">
              <div class="category-header">
                <span class="category-name">{{ item.category }}</span>
                <span class="category-value">{{ (item.accuracy * 100).toFixed(1) }}%</span>
              </div>
              <el-progress :percentage="Math.round(item.accuracy * 100)" :stroke-width="6"
                :color="getModelColor(currentModel.model_type)" :show-text="false" />
              <span class="category-samples">{{ item.samples }} 样本</span>
            </div>
          </div>
        </div>

        <div v-else class="no-accuracy">
          <el-icon :size="40" color="var(--text-placeholder)"><DataAnalysis /></el-icon>
          <p>暂无准确率数据</p>
          <span>模型推理后将自动统计准确率</span>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, reactive } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminApi } from '@/api/admin'

const models = ref([])
const loading = ref(false)
const filterType = ref('')
const showUploadDialog = ref(false)
const showAccuracyDialog = ref(false)
const currentModel = ref(null)
const accuracyData = ref({
  overall_accuracy: 0,
  total_samples: 0,
  total_corrections: 0,
  by_category: []
})
const uploading = ref(false)
const uploadRef = ref(null)
const uploadFormRef = ref(null)
const runtimeConfig = ref({})

const expandedSections = reactive({
  yolo: true,
  brand: true,
  classifier: true,
  color: true,
  material: true,
  llm: true
})

const uploadForm = ref({
  name: '',
  model_type: '',
  version: '',
  description: '',
  file: null,
  is_default: false
})

const uploadRules = {
  name: [{ required: true, message: '请输入模型名称', trigger: 'blur' }],
  model_type: [{ required: true, message: '请选择模型板块', trigger: 'change' }],
  version: [{ required: true, message: '请输入版本号', trigger: 'blur' }]
}

const modelSections = computed(() => {
  const sections = [
    {
      type: 'yolo',
      title: '鞋子检测',
      description: 'YOLO目标检测模型，定位图片中的鞋子位置并裁切',
      icon: 'Aim',
      color: '#4A90E2'
    },
    {
      type: 'brand',
      title: '品牌识别',
      description: 'YOLO分类模型，识别鞋子的品牌（Nike、Adidas等10个品牌）',
      icon: 'PriceTag',
      color: '#fa8c16'
    },
    {
      type: 'classifier',
      title: '鞋型分类',
      description: 'FastAI微调ResNet34模型，可识别36种鞋型（准确率89.6%）',
      icon: 'Grid',
      color: '#52c41a'
    },
    {
      type: 'color',
      title: '颜色分析',
      description: 'HSV色彩空间 + K-means聚类算法，提取鞋子主要颜色',
      icon: 'Brush',
      color: '#eb2f96'
    },
    {
      type: 'material',
      title: '材质分析',
      description: '多特征融合算法，识别鞋子材质（真皮、帆布、网面等）',
      icon: 'Box',
      color: '#9c27b0'
    },
    {
      type: 'llm',
      title: '大语言模型',
      description: 'OpenAI兼容API，生成洗涤建议和特征修正',
      icon: 'ChatDotRound',
      color: '#722ed1'
    }
  ]

  return sections.map(section => {
    const rt = runtimeConfig.value[section.type]
    if (rt) {
      const config = {}
      if (rt.framework) config['框架'] = rt.framework
      if (rt.model_path) config['模型路径'] = rt.model_path
      if (rt.model_file_exists !== undefined) config['文件存在'] = rt.model_file_exists ? '✓' : '✗'
      if (rt.confidence_threshold !== undefined) config['置信度阈值'] = rt.confidence_threshold
      if (rt.algorithm) config['算法'] = rt.algorithm
      if (rt.color_space) config['色彩空间'] = rt.color_space
      if (rt.features) config['特征'] = rt.features
      if (rt.model) config['模型'] = rt.model
      if (rt.base_url) config['API地址'] = rt.base_url
      if (rt.api_configured !== undefined) config['API已配置'] = rt.api_configured ? '✓' : '✗'
      if (rt.supported_brands) config['支持品牌'] = rt.supported_brands.join('、')
      if (rt.num_categories !== undefined) config['分类数'] = rt.num_categories
      if (rt.accuracy) config['准确率'] = rt.accuracy
      section.config = Object.keys(config).length > 0 ? config : null
    }
    const defaultModel = models.value.find(m => m.model_type === section.type && m.is_default)
    section.currentModel = defaultModel || null
    return section
  })
})

const filteredSections = computed(() => {
  if (!filterType.value) return modelSections.value
  return modelSections.value.filter(s => s.type === filterType.value)
})

onMounted(async () => {
  await Promise.all([loadModels(), loadRuntimeConfig()])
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

const loadRuntimeConfig = async () => {
  try {
    const res = await adminApi.getModelRuntimeConfig()
    runtimeConfig.value = res.data || {}
  } catch (error) {
    console.warn('加载运行时配置失败:', error)
  }
}

const getSectionModels = (sectionType) => {
  return models.value.filter(m => m.model_type === sectionType)
}

const toggleSection = (type) => {
  expandedSections[type] = !expandedSections[type]
}

const handleFilter = () => {}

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
    formData.append('name', uploadForm.value.name)
    formData.append('version', uploadForm.value.version)
    formData.append('description', uploadForm.value.description || '')
    formData.append('is_default', uploadForm.value.is_default)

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

const toggleModelStatus = async (model) => {
  const action = model.is_active ? '停用' : '启用'
  try {
    await ElMessageBox.confirm(`确定${action}模型「${model.name}」吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await adminApi.deleteModel(model.model_id)
    ElMessage.success(`已${action}`)
    await loadModels()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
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
      total_corrections: 0,
      by_category: []
    }
  } catch (error) {
    accuracyData.value = {
      overall_accuracy: model.accuracy || 0,
      total_samples: model.total_inferences || 0,
      total_corrections: 0,
      by_category: []
    }
  }
}

const resetUploadForm = () => {
  uploadForm.value = {
    name: '',
    model_type: '',
    version: '',
    description: '',
    file: null,
    is_default: false
  }
  uploadRef.value?.clearFiles()
}

const getModelTypeText = (type) => {
  const section = modelSections.value.find(s => s.type === type)
  return section ? section.title : type
}

const getModelIcon = (type) => {
  const section = modelSections.value.find(s => s.type === type)
  return section ? section.icon : 'Document'
}

const getModelColor = (type) => {
  const section = modelSections.value.find(s => s.type === type)
  return section ? section.color : '#4A90E2'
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
  background: var(--glass-bg);
  backdrop-filter: var(--blur-glass);
  -webkit-backdrop-filter: var(--blur-glass);
  padding: 28px;
  border-radius: var(--radius-xl);
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-card);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 28px;
}

.page-header h2 {
  font-size: 20px;
  font-weight: 600;
  background: linear-gradient(135deg, var(--primary-dark), var(--primary-color));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 12px;
  align-items: center;
}

.header-actions .el-button {
  border-radius: var(--radius-base);
}

.model-section {
  margin-bottom: 16px;
  border-radius: var(--radius-large);
  overflow: hidden;
  border: 1px solid var(--glass-border);
  background: rgba(255, 255, 255, 0.5);
  transition: var(--transition-base);
}

.model-section:hover {
  border-color: var(--primary-lighter);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 18px 24px;
  cursor: pointer;
  transition: var(--transition-base);
  user-select: none;
}

.section-header:hover {
  background: var(--primary-gradient-soft);
}

.section-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.section-icon {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  flex-shrink: 0;
}

.section-info h3 {
  font-size: 15px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 4px 0;
}

.section-info p {
  font-size: 12px;
  color: var(--text-secondary);
  margin: 0;
}

.section-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.collapse-icon {
  font-size: 14px;
  color: var(--text-secondary);
  transition: transform 0.3s ease;
}

.collapse-icon.expanded {
  transform: rotate(180deg);
}

.section-content {
  padding: 0 24px 20px;
}

.config-card {
  background: var(--primary-gradient-soft);
  border-radius: var(--radius-base);
  padding: 14px 18px;
  margin-bottom: 16px;
  border: 1px solid var(--border-color-light);
}

.config-header {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-regular);
  margin-bottom: 10px;
}

.config-items {
  display: flex;
  gap: 20px;
  flex-wrap: wrap;
}

.config-item {
  display: flex;
  gap: 6px;
  font-size: 12px;
}

.config-key {
  color: var(--text-secondary);
}

.config-value {
  color: var(--text-primary);
  font-weight: 500;
}

.models-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.model-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 18px;
  border-radius: var(--radius-base);
  background: var(--white);
  border: 1px solid var(--border-color-light);
  transition: var(--transition-base);
}

.model-item:hover {
  border-color: var(--primary-lighter);
  box-shadow: 0 2px 8px rgba(74, 144, 226, 0.08);
}

.model-item.is-default {
  border-left: 3px solid var(--primary-color);
}

.model-item.is-inactive {
  opacity: 0.6;
}

.model-main {
  display: flex;
  align-items: center;
  gap: 14px;
  flex: 1;
  min-width: 0;
}

.model-status {
  flex-shrink: 0;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: block;
}

.status-dot.default {
  background: var(--primary-color);
  box-shadow: 0 0 6px rgba(74, 144, 226, 0.4);
}

.status-dot.active {
  background: var(--success-color, #52c41a);
}

.status-dot.inactive {
  background: var(--text-placeholder);
}

.model-info {
  flex: 1;
  min-width: 0;
}

.model-name-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}

.model-name {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
}

.model-meta {
  display: flex;
  gap: 16px;
  font-size: 12px;
  color: var(--text-secondary);
}

.model-desc {
  font-size: 12px;
  color: var(--text-placeholder);
  margin-top: 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.model-actions {
  display: flex;
  gap: 4px;
  flex-shrink: 0;
}

.empty-section {
  text-align: center;
  padding: 30px 0;
  color: var(--text-placeholder);
}

.empty-section p {
  margin-top: 8px;
  font-size: 13px;
}

.no-data {
  padding: 60px 0;
}

.accuracy-detail {
  padding: 10px 0;
}

.detail-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
}

.detail-icon {
  width: 56px;
  height: 56px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  flex-shrink: 0;
}

.detail-title h3 {
  font-size: 18px;
  font-weight: 600;
  margin: 0 0 8px 0;
  color: var(--text-primary);
}

.detail-tags {
  display: flex;
  gap: 6px;
}

.detail-stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.detail-stat-item {
  background: var(--primary-gradient-soft);
  padding: 18px;
  border-radius: var(--radius-base);
  text-align: center;
  border: 1px solid var(--border-color-light);
}

.detail-stat-value {
  font-size: 20px;
  font-weight: 700;
  color: var(--primary-color);
  margin-bottom: 4px;
}

.detail-stat-label {
  font-size: 12px;
  color: var(--text-secondary);
}

.detail-desc {
  margin-bottom: 24px;
}

.detail-desc h4 {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.detail-desc p {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.6;
  margin: 0;
}

.overall-accuracy {
  display: flex;
  align-items: center;
  gap: 30px;
  padding: 24px;
  background: var(--primary-gradient-soft);
  border-radius: var(--radius-large);
  margin-bottom: 20px;
  border: 1px solid var(--border-color-light);
}

.dashboard-value {
  font-size: 24px;
  font-weight: 700;
  color: var(--primary-color);
}

.dashboard-label {
  font-size: 11px;
  color: var(--text-secondary);
}

.accuracy-meta {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 13px;
  color: var(--text-secondary);
}

.accuracy-chart h4,
.accuracy-chart h5 {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 12px 0;
}

.category-accuracy {
  margin-top: 16px;
}

.category-item {
  margin-bottom: 12px;
}

.category-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 4px;
}

.category-name {
  font-size: 13px;
  color: var(--text-primary);
  font-weight: 500;
}

.category-value {
  font-size: 13px;
  color: var(--primary-color);
  font-weight: 600;
}

.category-samples {
  font-size: 11px;
  color: var(--text-placeholder);
  margin-top: 2px;
  display: block;
}

.no-accuracy {
  text-align: center;
  padding: 40px 0;
  color: var(--text-placeholder);
}

.no-accuracy p {
  margin: 12px 0 4px;
  font-size: 14px;
}

.no-accuracy span {
  font-size: 12px;
}

@media (max-width: 768px) {
  .model-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }

  .model-actions {
    width: 100%;
  }

  .detail-stats {
    grid-template-columns: 1fr;
  }

  .overall-accuracy {
    flex-direction: column;
    text-align: center;
  }
}
</style>
