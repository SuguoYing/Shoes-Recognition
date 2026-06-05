<template>
  <div class="advice-page">
    <div class="container">
      <div class="page-header">
        <el-button class="back-btn" @click="goBack">
          <el-icon><ArrowLeft /></el-icon>
          返回
        </el-button>
        <h1>洗涤建议</h1>
        <p>根据识别结果为您定制的专业洗护方案。</p>
      </div>

      <div v-if="loading" class="loading-container">
        <el-icon class="loading-icon" :size="60">
          <Loading />
        </el-icon>
        <p>正在加载洗涤方案...</p>
      </div>

      <div v-else-if="plan" class="advice-container">
        <div class="plan-header">
          <div class="plan-info">
            <h2>{{ plan.name }}</h2>
            <div class="plan-meta">
              <el-tag type="primary">{{ plan.category }}</el-tag>
              <el-tag v-if="plan.material" type="success">{{ plan.material }}</el-tag>
              <el-tag type="warning">{{ dirtLevelText }}</el-tag>
            </div>
          </div>
        </div>

        <div class="plan-content">
          <!-- Markdown 内容渲染区域 -->
          <div class="markdown-section">
            <div class="markdown-content" v-html="renderedMarkdown"></div>
          </div>

          <!-- 侧边栏信息 -->
          <div class="sidebar">
            <div class="info-card ai-model-card" v-if="plan.llmModel">
              <div class="card-header" @click="showAiModelInfo = !showAiModelInfo">
                <h3>AI 模型信息</h3>
                <el-button text size="small">
                  <el-icon>
                    <component :is="showAiModelInfo ? 'ArrowUp' : 'ArrowDown'" />
                  </el-icon>
                  {{ showAiModelInfo ? '收起' : '展开' }}
                </el-button>
              </div>
              <div v-show="showAiModelInfo" class="info-list">
                <div class="info-item">
                  <span class="info-label">模型</span>
                  <span class="info-value">{{ plan.llmModel }}</span>
                </div>
                <div class="info-item">
                  <span class="info-label">输入Tokens</span>
                  <span class="info-value">{{ plan.inputTokens }}</span>
                </div>
                <div class="info-item">
                  <span class="info-label">输出Tokens</span>
                  <span class="info-value">{{ plan.outputTokens }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div v-else class="empty-container">
        <el-icon :size="60" color="var(--text-secondary)">
          <DocumentDelete />
        </el-icon>
        <p>未找到洗涤方案</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { adviceApi } from '@/api/advice'
import { marked } from 'marked'
import { getDirtLevelText } from '@/constants/options'

const route = useRoute()
const router = useRouter()
const loading = ref(true)
const plan = ref(null)
const showAiModelInfo = ref(false)

const goBack = () => {
  router.back()
}

const dirtLevelText = computed(() => {
  if (!plan.value) return ''
  return getDirtLevelText(plan.value.dirtLevel)
})

const DIRT_LEVEL_MAP = {
  clean: '干净',
  light: '轻微脏污',
  moderate: '中度脏污',
  medium: '中度脏污',
  heavy: '重度脏污',
  severe: '严重脏污'
}

const replaceDirtLevelInMarkdown = (markdown) => {
  if (!markdown) return ''
  return markdown.replace(
    /脏污程度[：:]\s*(clean|light|moderate|medium|heavy|severe)/gi,
    (match, level) => `脏污程度：${DIRT_LEVEL_MAP[level.toLowerCase()] || level}`
  )
}

const renderedMarkdown = computed(() => {
  if (!plan.value?.contentMarkdown) return ''
  return marked(replaceDirtLevelInMarkdown(plan.value.contentMarkdown))
})

onMounted(async () => {
  const instanceId = route.params.instanceId
  if (!instanceId) {
    ElMessage.error('无效的访问参数')
    return
  }
  try {
    const res = await adviceApi.getPlanById(instanceId)
    plan.value = res.data
  } catch (error) {
    ElMessage.error('获取洗涤方案失败')
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.advice-page {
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

.empty-container {
  text-align: center;
  padding: 100px 0;
  color: var(--text-secondary);
}

.empty-container p {
  margin-top: 20px;
  font-size: 16px;
}

.plan-header {
  background: var(--glass-bg);
  backdrop-filter: var(--blur-glass);
  -webkit-backdrop-filter: var(--blur-glass);
  padding: 32px;
  border-radius: var(--radius-xl);
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-card);
  margin-bottom: 32px;
  transition: var(--transition-smooth);
}

.plan-header:hover {
  box-shadow: var(--shadow-card-hover);
}

.plan-info h2 {
  font-size: 24px;
  font-weight: 700;
  background: linear-gradient(135deg, var(--primary-dark), var(--primary-color));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 16px;
}

.plan-meta {
  display: flex;
  gap: 10px;
}

.plan-content {
  display: grid;
  grid-template-columns: 1fr 350px;
  gap: 32px;
}

.markdown-section {
  background: var(--glass-bg);
  backdrop-filter: var(--blur-glass);
  -webkit-backdrop-filter: var(--blur-glass);
  padding: 32px;
  border-radius: var(--radius-xl);
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-card);
}

.markdown-content {
  font-size: 15px;
  line-height: 1.8;
  color: var(--text-primary);
}

.markdown-content :deep(h2) {
  font-size: 22px;
  font-weight: 600;
  background: linear-gradient(135deg, var(--primary-dark), var(--primary-color));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin: 30px 0 20px;
  padding-bottom: 10px;
  border-bottom: 2px solid var(--primary-lighter);
}

.markdown-content :deep(h3) {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 25px 0 15px;
}

.markdown-content :deep(h4) {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-secondary);
  margin: 20px 0 10px;
}

.markdown-content :deep(p) {
  margin: 12px 0;
  line-height: 1.8;
}

.markdown-content :deep(ul),
.markdown-content :deep(ol) {
  margin: 15px 0;
  padding-left: 25px;
}

.markdown-content :deep(li) {
  margin: 8px 0;
  line-height: 1.6;
}

.markdown-content :deep(strong) {
  font-weight: 600;
  color: var(--primary-color);
}

.markdown-content :deep(code) {
  background: var(--primary-gradient-soft);
  padding: 2px 8px;
  border-radius: var(--radius-small);
  font-family: monospace;
  font-size: 14px;
  border: 1px solid var(--border-color-light);
}

.markdown-content :deep(blockquote) {
  border-left: 4px solid var(--primary-color);
  padding: 12px 20px;
  margin: 15px 0;
  background: var(--primary-gradient-soft);
  border-radius: 0 var(--radius-small) var(--radius-small) 0;
  color: var(--text-regular);
}

.sidebar {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.info-card {
  background: var(--glass-bg);
  backdrop-filter: var(--blur-glass);
  -webkit-backdrop-filter: var(--blur-glass);
  padding: 24px;
  border-radius: var(--radius-large);
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-card);
  transition: var(--transition-smooth);
}

.info-card:hover {
  box-shadow: var(--shadow-card-hover);
}

.info-card h3 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 15px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.ai-model-card .card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: pointer;
  margin-bottom: 15px;
  transition: var(--transition-base);
}

.ai-model-card .card-header:hover {
  opacity: 0.8;
}

.ai-model-card .card-header h3 {
  margin: 0;
}

.info-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: var(--primary-gradient-soft);
  border-radius: var(--radius-base);
  border: 1px solid var(--border-color-light);
  transition: var(--transition-base);
}

.info-item:hover {
  background: rgba(255, 255, 255, 0.8);
}

.info-label {
  font-size: 14px;
  color: var(--text-secondary);
}

.info-value {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
}

@media (max-width: 1024px) {
  .plan-content {
    grid-template-columns: 1fr;
  }

  .plan-header {
    text-align: center;
  }
}
</style>
