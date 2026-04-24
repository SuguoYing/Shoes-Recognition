<template>
  <div class="advice-page">
    <div class="container">
      <div class="page-header">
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
          <div class="plan-stats">
            <div class="stat">
              <el-icon :size="24">
                <Timer />
              </el-icon>
              <span>预计时间: {{ plan.estimatedTime }}分钟</span>
            </div>
            <div class="stat">
              <el-icon :size="24">
                <Wallet />
              </el-icon>
              <span>预计花费: ¥{{ plan.estimatedCost }}</span>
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
            <div class="info-card">
              <h3>方案信息</h3>
              <div class="info-list">
                <div class="info-item">
                  <span class="info-label">品牌</span>
                  <span class="info-value">{{ plan.brand || '未知' }}</span>
                </div>
                <div class="info-item">
                  <span class="info-label">颜色</span>
                  <span class="info-value">{{ plan.color || '未知' }}</span>
                </div>
                <div class="info-item">
                  <span class="info-label">难度</span>
                  <span class="info-value">{{ difficultyText }}</span>
                </div>
              </div>
            </div>

            <div class="info-card" v-if="plan.llmModel">
              <h3>AI 模型信息</h3>
              <div class="info-list">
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
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { adviceApi } from '@/api/advice'
import { marked } from 'marked'

const route = useRoute()
const loading = ref(true)
const plan = ref(null)

const dirtLevelText = computed(() => {
  if (!plan.value) return ''
  const level = plan.value.dirtLevel
  if (level === 'light' || level === 'clean') return '轻度脏污'
  if (level === 'medium' || level === 'moderate') return '中度脏污'
  if (level === 'heavy' || level === 'severe') return '重度脏污'
  return '未知'
})

const difficultyText = computed(() => {
  if (!plan.value) return ''
  const level = plan.value.difficultyLevel
  if (level === 'easy') return '简单'
  if (level === 'medium') return '中等'
  if (level === 'hard') return '困难'
  return level || '未知'
})

const renderedMarkdown = computed(() => {
  if (!plan.value?.contentMarkdown) return ''
  return marked(plan.value.contentMarkdown)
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
  background: var(--white);
  padding: 30px;
  border-radius: var(--radius-large);
  box-shadow: var(--shadow-light);
  margin-bottom: 30px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.plan-info h2 {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 15px;
}

.plan-meta {
  display: flex;
  gap: 10px;
}

.plan-stats {
  display: flex;
  gap: 30px;
}

.stat {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--text-secondary);
  font-size: 15px;
}

.stat .el-icon {
  color: var(--primary-color);
}

.plan-content {
  display: grid;
  grid-template-columns: 1fr 350px;
  gap: 30px;
}

.markdown-section {
  background: var(--white);
  padding: 30px;
  border-radius: var(--radius-large);
  box-shadow: var(--shadow-light);
}

.markdown-content {
  font-size: 15px;
  line-height: 1.8;
  color: var(--text-primary);
}

.markdown-content :deep(h2) {
  font-size: 22px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 30px 0 20px;
  padding-bottom: 10px;
  border-bottom: 2px solid var(--primary-color);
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
  background: var(--background-light);
  padding: 2px 6px;
  border-radius: 4px;
  font-family: monospace;
  font-size: 14px;
}

.markdown-content :deep(blockquote) {
  border-left: 4px solid var(--primary-color);
  padding-left: 15px;
  margin: 15px 0;
  color: var(--text-secondary);
  font-style: italic;
}

.sidebar {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.info-card {
  background: var(--white);
  padding: 25px;
  border-radius: var(--radius-base);
  box-shadow: var(--shadow-light);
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

.info-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px;
  background: var(--background-light);
  border-radius: var(--radius-small);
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
    flex-direction: column;
    gap: 20px;
    text-align: center;
  }

  .plan-stats {
    justify-content: center;
  }
}
</style>
