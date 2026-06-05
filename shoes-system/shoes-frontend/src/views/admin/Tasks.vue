<template>
  <div class="tasks-page">
    <!-- 筛选栏 -->
    <el-card class="filter-card" shadow="never">
      <el-form :model="filterForm" inline>
        <el-form-item label="状态">
          <el-select v-model="filterForm.status" placeholder="全部状态" clearable>
            <el-option label="待处理" value="pending" />
            <el-option label="处理中" value="processing" />
            <el-option label="已完成" value="completed" />
            <el-option label="失败" value="failed" />
            <el-option label="已取消" value="cancelled" />
          </el-select>
        </el-form-item>
        <el-form-item label="用户ID">
          <el-input v-model="filterForm.user_id" placeholder="输入用户ID" clearable />
        </el-form-item>
        <el-form-item label="日期范围">
          <el-date-picker
            v-model="filterForm.dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 任务列表 -->
    <el-card class="table-card" shadow="never">
      <el-table :data="taskList" v-loading="loading" stripe>
        <el-table-column type="index" width="50" />
        <el-table-column label="任务ID" prop="task_id" min-width="200" show-overflow-tooltip />
        <el-table-column label="缩略图" width="100">
          <template #default="{ row }">
            <el-image
              :src="getImageUrl(row.thumbnail_url)"
              :preview-src-list="[getImageUrl(row.thumbnail_url)]"
              fit="cover"
              style="width: 60px; height: 60px; border-radius: 4px;"
            />
          </template>
        </el-table-column>
        <el-table-column label="主要识别" min-width="150">
          <template #default="{ row }">
            <div v-if="row.primary_shoe">
              <div>{{ row.primary_shoe.shoe_type }}</div>
              <div class="text-secondary">{{ row.primary_shoe.brand }}</div>
              <el-tag size="small" :type="getConfidenceType(row.primary_shoe.confidence)">
                {{ (row.primary_shoe.confidence * 100).toFixed(1) }}%
              </el-tag>
            </div>
            <span v-else class="text-secondary">无识别结果</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="进度" width="120">
          <template #default="{ row }">
            <el-progress :percentage="row.progress" :status="getProgressStatus(row.status)" />
          </template>
        </el-table-column>
        <el-table-column label="用户" min-width="150">
          <template #default="{ row }">
            <div v-if="row.user">
              <div>{{ row.user.username }}</div>
              <div class="text-secondary">{{ row.user.email }}</div>
            </div>
            <span v-else class="text-secondary">未知用户</span>
          </template>
        </el-table-column>
        <el-table-column label="处理时间" prop="processing_time_ms" width="120">
          <template #default="{ row }">
            {{ formatProcessingTime(row.processing_time_ms) }}
          </template>
        </el-table-column>
        <el-table-column label="创建时间" prop="created_at" width="180" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="viewDetail(row)">
              详情
            </el-button>
            <el-button
              v-if="row.status === 'failed' || row.status === 'cancelled'"
              type="success"
              link
              @click="retryTask(row)"
            >
              重试
            </el-button>
            <el-button
              v-if="row.status === 'processing'"
              type="warning"
              link
              @click="cancelTask(row)"
            >
              取消
            </el-button>
            <el-button type="danger" link @click="deleteTask(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.page_size"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next"
          @size-change="handleSizeChange"
          @current-change="handlePageChange"
        />
      </div>
    </el-card>

    <!-- 任务详情对话框 -->
    <el-dialog v-model="detailVisible" title="任务详情" width="800px">
      <el-descriptions :column="2" border v-if="currentTask">
        <el-descriptions-item label="任务ID">{{ currentTask.task_id }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(currentTask.status)">
            {{ getStatusText(currentTask.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="当前阶段">{{ currentTask.current_stage }}</el-descriptions-item>
        <el-descriptions-item label="进度">{{ currentTask.progress }}%</el-descriptions-item>
        <el-descriptions-item label="YOLO版本">{{ currentTask.yolo_model_version }}</el-descriptions-item>
        <el-descriptions-item label="检测数量">{{ currentTask.total_shoes_detected }}</el-descriptions-item>
        <el-descriptions-item label="处理时间">{{ formatProcessingTime(currentTask.total_processing_ms) }}</el-descriptions-item>
        <el-descriptions-item label="错误码">{{ currentTask.error_code || '-' }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ currentTask.created_at }}</el-descriptions-item>
        <el-descriptions-item label="完成时间">{{ currentTask.completed_at || '-' }}</el-descriptions-item>
        <el-descriptions-item label="错误信息" :span="2">{{ currentTask.error_message || '-' }}</el-descriptions-item>
      </el-descriptions>

      <h4 class="section-title">识别结果</h4>
      <el-table :data="currentTask?.shoes || []" stripe size="small">
        <el-table-column type="index" width="50" />
        <el-table-column label="鞋型" prop="shoe_type" />
        <el-table-column label="品牌" prop="brand" />
        <el-table-column label="材质" prop="material" />
        <el-table-column label="颜色" prop="color" />
        <el-table-column label="脏污程度" prop="dirt_level" />
        <el-table-column label="置信度">
          <template #default="{ row }">
            {{ (row.confidence * 100).toFixed(1) }}%
          </template>
        </el-table-column>
      </el-table>

      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button type="primary" @click="viewLLMInput" v-if="currentTask?.task_id">
          查看LLM输入
        </el-button>
      </template>
    </el-dialog>

    <!-- LLM输入对话框 -->
    <el-dialog v-model="llmInputVisible" title="LLM原始输入" width="900px">
      <div v-if="llmInputData" class="llm-content">
        <el-tabs>
          <el-tab-pane label="输入上下文">
            <pre class="code-block">{{ llmInputData.llm_input_context }}</pre>
          </el-tab-pane>
          <el-tab-pane label="原始响应">
            <pre class="code-block">{{ llmInputData.raw_response }}</pre>
          </el-tab-pane>
          <el-tab-pane label="解析结果">
            <pre class="code-block">{{ llmInputData.content_markdown }}</pre>
          </el-tab-pane>
        </el-tabs>
        <div class="llm-meta">
          <span>模型: {{ llmInputData.llm_model }}</span>
          <span>输入Token: {{ llmInputData.input_token_count }}</span>
          <span>输出Token: {{ llmInputData.output_token_count }}</span>
        </div>
      </div>
      <template #footer>
        <el-button @click="llmInputVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminApi } from '@/api/admin'

const loading = ref(false)
const taskList = ref([])
const detailVisible = ref(false)
const llmInputVisible = ref(false)
const currentTask = ref(null)
const llmInputData = ref(null)

const filterForm = reactive({
  status: '',
  user_id: '',
  dateRange: null
})

const pagination = reactive({
  page: 1,
  page_size: 20,
  total: 0,
  total_pages: 1
})

const getImageUrl = (url) => {
  if (!url) return ''
  return url.startsWith('http') ? url : `http://localhost:3000${url}`
}

const getStatusType = (status) => {
  const map = {
    pending: 'info',
    processing: 'warning',
    completed: 'success',
    failed: 'danger',
    cancelled: ''
  }
  return map[status] || ''
}

const getStatusText = (status) => {
  const map = {
    pending: '待处理',
    processing: '处理中',
    completed: '已完成',
    failed: '失败',
    cancelled: '已取消'
  }
  return map[status] || status
}

const getProgressStatus = (status) => {
  if (status === 'failed') return 'exception'
  if (status === 'completed') return 'success'
  return ''
}

const getConfidenceType = (confidence) => {
  if (confidence >= 0.8) return 'success'
  if (confidence >= 0.6) return 'warning'
  return 'danger'
}

const formatProcessingTime = (ms) => {
  if (!ms) return '-'
  if (ms < 1000) return `${ms}ms`
  return `${(ms / 1000).toFixed(2)}s`
}

const loadTasks = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.page_size,
      status: filterForm.status || undefined,
      user_id: filterForm.user_id || undefined
    }
    if (filterForm.dateRange && filterForm.dateRange.length === 2) {
      params.start_date = filterForm.dateRange[0]
      params.end_date = filterForm.dateRange[1]
    }
    const res = await adminApi.getTasks(params)
    taskList.value = res.data?.items || []
    pagination.total = res.data?.total || 0
    pagination.total_pages = res.data?.total_pages || 1
  } catch (error) {
    ElMessage.error('获取任务列表失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.page = 1
  loadTasks()
}

const handleReset = () => {
  filterForm.status = ''
  filterForm.user_id = ''
  filterForm.dateRange = null
  pagination.page = 1
  loadTasks()
}

const handlePageChange = (page) => {
  pagination.page = page
  loadTasks()
}

const handleSizeChange = (size) => {
  pagination.page_size = size
  pagination.page = 1
  loadTasks()
}

const viewDetail = async (row) => {
  try {
    const res = await adminApi.getTaskDetail(row.task_id)
    currentTask.value = res.data
    detailVisible.value = true
  } catch (error) {
    ElMessage.error('获取任务详情失败')
  }
}

const viewLLMInput = async () => {
  if (!currentTask.value?.task_id) return
  try {
    const res = await adminApi.getLLMInput(currentTask.value.task_id)
    llmInputData.value = res.data
    llmInputVisible.value = true
  } catch (error) {
    ElMessage.error('获取LLM输入失败')
  }
}

const retryTask = async (row) => {
  try {
    await ElMessageBox.confirm('确定要重试该任务吗？', '提示', {
      type: 'warning'
    })
    await adminApi.retryTask(row.task_id)
    ElMessage.success('任务已重新提交')
    loadTasks()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('重试失败')
    }
  }
}

const cancelTask = async (row) => {
  try {
    await ElMessageBox.confirm('确定要取消该任务吗？', '提示', {
      type: 'warning'
    })
    await adminApi.cancelTask(row.task_id)
    ElMessage.success('任务已取消')
    loadTasks()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('取消失败')
    }
  }
}

const deleteTask = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该任务吗？此操作不可恢复！', '警告', {
      type: 'danger'
    })
    await adminApi.deleteTask(row.task_id)
    ElMessage.success('任务已删除')
    loadTasks()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  loadTasks()
})
</script>

<style scoped>
.tasks-page {
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.filter-card {
  border-radius: var(--radius-xl) !important;
  border: 1px solid var(--glass-border) !important;
  background: var(--glass-bg) !important;
  backdrop-filter: var(--blur-glass) !important;
  -webkit-backdrop-filter: var(--blur-glass) !important;
  box-shadow: var(--shadow-card) !important;
  transition: var(--transition-smooth) !important;
}

.filter-card:hover {
  box-shadow: var(--shadow-card-hover) !important;
}

.table-card {
  border-radius: var(--radius-xl) !important;
  border: 1px solid var(--glass-border) !important;
  background: var(--glass-bg) !important;
  backdrop-filter: var(--blur-glass) !important;
  -webkit-backdrop-filter: var(--blur-glass) !important;
  box-shadow: var(--shadow-card) !important;
  transition: var(--transition-smooth) !important;
}

.table-card:hover {
  box-shadow: var(--shadow-card-hover) !important;
}

.pagination-wrapper {
  display: flex;
  justify-content: flex-end;
  margin-top: 24px;
}

.text-secondary {
  color: var(--text-secondary);
  font-size: 12px;
}

.section-title {
  margin: 24px 0 12px;
  font-size: 16px;
  font-weight: 600;
  background: linear-gradient(135deg, var(--primary-dark), var(--primary-color));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.llm-content {
  max-height: 600px;
  overflow: auto;
}

.code-block {
  background: linear-gradient(135deg, #f8fafc 0%, #f0f4f8 100%);
  padding: 18px;
  border-radius: var(--radius-base);
  overflow: auto;
  max-height: 400px;
  font-family: 'JetBrains Mono', 'Fira Code', monospace;
  font-size: 13px;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-all;
  border: 1px solid var(--border-color-light);
}

.llm-meta {
  margin-top: 18px;
  padding-top: 18px;
  border-top: 1px solid rgba(74, 144, 226, 0.08);
  display: flex;
  gap: 24px;
  color: var(--text-secondary);
  font-size: 13px;
}

.llm-meta span {
  background: var(--primary-gradient-soft);
  padding: 4px 12px;
  border-radius: var(--radius-small);
  border: 1px solid var(--border-color-light);
}
</style>
