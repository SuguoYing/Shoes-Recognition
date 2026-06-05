<template>
  <div class="suggestions-page">
    <!-- 筛选栏 -->
    <el-card class="filter-card" shadow="never">
      <el-form :model="filterForm" inline>
        <el-form-item label="关键词">
          <el-input v-model="filterForm.keyword" placeholder="搜索内容" clearable />
        </el-form-item>
        <el-form-item label="难度">
          <el-select v-model="filterForm.difficulty" placeholder="全部难度" clearable>
            <el-option label="简单" value="easy" />
            <el-option label="中等" value="medium" />
            <el-option label="困难" value="hard" />
          </el-select>
        </el-form-item>
        <el-form-item label="模型">
          <el-select v-model="filterForm.llm_model" placeholder="全部模型" clearable>
            <el-option
              v-for="model in modelOptions"
              :key="model"
              :label="model"
              :value="model"
            />
          </el-select>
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

    <!-- 建议列表 -->
    <el-card class="table-card" shadow="never">
      <el-table :data="suggestionList" v-loading="loading" stripe>
        <el-table-column type="index" width="50" />
        <el-table-column label="建议ID" prop="suggestion_id" min-width="180" show-overflow-tooltip />
        <el-table-column label="鞋型" prop="shoe_type" min-width="120" />
        <el-table-column label="品牌" prop="brand" min-width="100">
          <template #default="{ row }">
            {{ row.brand || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="材质" prop="material" min-width="100">
          <template #default="{ row }">
            {{ row.material || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="难度" width="100">
          <template #default="{ row }">
            <el-tag :type="getDifficultyType(row.difficulty_level)">
              {{ getDifficultyText(row.difficulty_level) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="预计时间" width="100">
          <template #default="{ row }">
            {{ row.estimated_time }}分钟
          </template>
        </el-table-column>
        <el-table-column label="预计花费" width="100">
          <template #default="{ row }">
            ¥{{ row.estimated_cost.toFixed(2) }}
          </template>
        </el-table-column>
        <el-table-column label="内容预览" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">
            {{ row.content_preview || '无内容' }}
          </template>
        </el-table-column>
        <el-table-column label="LLM模型" prop="llm_model" min-width="150" show-overflow-tooltip />
        <el-table-column label="Token" width="120">
          <template #default="{ row }">
            <el-tooltip content="输入/输出">
              <span>{{ row.input_token_count || 0 }} / {{ row.output_token_count || 0 }}</span>
            </el-tooltip>
          </template>
        </el-table-column>
        <el-table-column label="创建时间" prop="created_at" width="180" />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="viewDetail(row)">
              详情
            </el-button>
            <el-button type="danger" link @click="deleteSuggestion(row)">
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

    <!-- 详情对话框 -->
    <el-dialog v-model="detailVisible" title="建议内容详情" width="900px">
      <el-descriptions :column="2" border v-if="currentSuggestion">
        <el-descriptions-item label="建议ID">{{ currentSuggestion.suggestion_id }}</el-descriptions-item>
        <el-descriptions-item label="实例ID">{{ currentSuggestion.instance_id }}</el-descriptions-item>
        <el-descriptions-item label="难度">
          <el-tag :type="getDifficultyType(currentSuggestion.difficulty_level)">
            {{ getDifficultyText(currentSuggestion.difficulty_level) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="预计时间">{{ currentSuggestion.estimated_time }}分钟</el-descriptions-item>
        <el-descriptions-item label="预计花费">¥{{ currentSuggestion.estimated_cost?.toFixed(2) }}</el-descriptions-item>
        <el-descriptions-item label="LLM模型">{{ currentSuggestion.llm_model }}</el-descriptions-item>
        <el-descriptions-item label="输入Token">{{ currentSuggestion.input_token_count || 0 }}</el-descriptions-item>
        <el-descriptions-item label="输出Token">{{ currentSuggestion.output_token_count || 0 }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ currentSuggestion.created_at }}</el-descriptions-item>
      </el-descriptions>

      <h4 class="section-title">鞋类信息</h4>
      <el-descriptions :column="3" border v-if="currentSuggestion?.shoe_info">
        <el-descriptions-item label="鞋型">{{ currentSuggestion.shoe_info.shoe_type || '-' }}</el-descriptions-item>
        <el-descriptions-item label="品牌">{{ currentSuggestion.shoe_info.brand || '-' }}</el-descriptions-item>
        <el-descriptions-item label="材质">{{ currentSuggestion.shoe_info.material || '-' }}</el-descriptions-item>
        <el-descriptions-item label="颜色">{{ currentSuggestion.shoe_info.color || '-' }}</el-descriptions-item>
        <el-descriptions-item label="脏污程度">{{ currentSuggestion.shoe_info.dirt_level || '-' }}</el-descriptions-item>
      </el-descriptions>

      <h4 class="section-title">建议内容</h4>
      <div class="markdown-content" v-html="renderedContent"></div>

      <h4 class="section-title">LLM输入上下文</h4>
      <el-collapse>
        <el-collapse-item title="点击查看原始输入">
          <pre class="code-block">{{ currentSuggestion?.llm_input_context }}</pre>
        </el-collapse-item>
      </el-collapse>

      <h4 class="section-title">原始响应</h4>
      <el-collapse>
        <el-collapse-item title="点击查看原始响应">
          <pre class="code-block">{{ currentSuggestion?.raw_llm_response }}</pre>
        </el-collapse-item>
      </el-collapse>

      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button type="primary" @click="openEditDialog">编辑</el-button>
      </template>
    </el-dialog>

    <!-- 编辑对话框 -->
    <el-dialog v-model="editVisible" title="编辑建议内容" width="700px">
      <el-form :model="editForm" label-width="100px">
        <el-form-item label="难度等级">
          <el-radio-group v-model="editForm.difficulty_level">
            <el-radio-button value="easy">简单</el-radio-button>
            <el-radio-button value="medium">中等</el-radio-button>
            <el-radio-button value="hard">困难</el-radio-button>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="预计时间">
          <el-input-number v-model="editForm.estimated_time" :min="5" :max="300" />
          <span class="form-unit">分钟</span>
        </el-form-item>
        <el-form-item label="预计花费">
          <el-input-number v-model="editForm.estimated_cost" :min="0" :precision="2" />
          <span class="form-unit">元</span>
        </el-form-item>
        <el-form-item label="建议内容">
          <el-input
            v-model="editForm.content_markdown"
            type="textarea"
            :rows="10"
            placeholder="输入Markdown格式的建议内容"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" @click="saveEdit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { marked } from 'marked'
import { adminApi } from '@/api/admin'

const loading = ref(false)
const suggestionList = ref([])
const detailVisible = ref(false)
const editVisible = ref(false)
const currentSuggestion = ref(null)
const modelOptions = ref([])

const filterForm = reactive({
  keyword: '',
  difficulty: '',
  llm_model: ''
})

const editForm = reactive({
  difficulty_level: 'medium',
  estimated_time: 30,
  estimated_cost: 0,
  content_markdown: ''
})

const pagination = reactive({
  page: 1,
  page_size: 20,
  total: 0,
  total_pages: 1
})

const renderedContent = computed(() => {
  if (!currentSuggestion.value?.content_markdown) return ''
  return marked(currentSuggestion.value.content_markdown)
})

const getDifficultyType = (level) => {
  const map = {
    easy: 'success',
    medium: 'warning',
    hard: 'danger'
  }
  return map[level] || ''
}

const getDifficultyText = (level) => {
  const map = {
    easy: '简单',
    medium: '中等',
    hard: '困难'
  }
  return map[level] || level
}

const loadSuggestions = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.page_size,
      keyword: filterForm.keyword || undefined,
      difficulty: filterForm.difficulty || undefined,
      llm_model: filterForm.llm_model || undefined
    }
    const res = await adminApi.getSuggestions(params)
    suggestionList.value = res.data?.items || []
    pagination.total = res.data?.total || 0
    pagination.total_pages = res.data?.total_pages || 1
  } catch (error) {
    ElMessage.error('获取建议列表失败')
  } finally {
    loading.value = false
  }
}

const loadModels = async () => {
  try {
    const res = await adminApi.getLLMModels()
    modelOptions.value = res.data || []
  } catch (error) {
    console.error('获取模型列表失败:', error)
  }
}

const handleSearch = () => {
  pagination.page = 1
  loadSuggestions()
}

const handleReset = () => {
  filterForm.keyword = ''
  filterForm.difficulty = ''
  filterForm.llm_model = ''
  pagination.page = 1
  loadSuggestions()
}

const handlePageChange = (page) => {
  pagination.page = page
  loadSuggestions()
}

const handleSizeChange = (size) => {
  pagination.page_size = size
  pagination.page = 1
  loadSuggestions()
}

const viewDetail = async (row) => {
  try {
    const res = await adminApi.getSuggestionDetail(row.suggestion_id)
    currentSuggestion.value = res.data
    detailVisible.value = true
  } catch (error) {
    ElMessage.error('获取建议详情失败')
  }
}

const openEditDialog = () => {
  if (!currentSuggestion.value) return
  editForm.difficulty_level = currentSuggestion.value.difficulty_level || 'medium'
  editForm.estimated_time = currentSuggestion.value.estimated_time || 30
  editForm.estimated_cost = currentSuggestion.value.estimated_cost || 0
  editForm.content_markdown = currentSuggestion.value.content_markdown || ''
  editVisible.value = true
}

const saveEdit = async () => {
  if (!currentSuggestion.value) return
  try {
    await adminApi.updateSuggestion(currentSuggestion.value.suggestion_id, {
      difficulty_level: editForm.difficulty_level,
      estimated_time: editForm.estimated_time,
      estimated_cost: editForm.estimated_cost,
      content_markdown: editForm.content_markdown
    })
    ElMessage.success('更新成功')
    editVisible.value = false
    detailVisible.value = false
    loadSuggestions()
  } catch (error) {
    ElMessage.error('更新失败')
  }
}

const deleteSuggestion = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该建议内容吗？此操作不可恢复！', '警告', {
      type: 'danger'
    })
    await adminApi.deleteSuggestion(row.suggestion_id)
    ElMessage.success('删除成功')
    loadSuggestions()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  loadSuggestions()
  loadModels()
})
</script>

<style scoped>
.suggestions-page {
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

.section-title {
  margin: 24px 0 12px;
  font-size: 16px;
  font-weight: 600;
  background: linear-gradient(135deg, var(--primary-dark), var(--primary-color));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.markdown-content {
  background: linear-gradient(135deg, #f8fafc 0%, #f0f4f8 100%);
  padding: 24px;
  border-radius: var(--radius-large);
  line-height: 1.8;
  border: 1px solid var(--border-color-light);
}

.markdown-content :deep(h1),
.markdown-content :deep(h2),
.markdown-content :deep(h3),
.markdown-content :deep(h4) {
  margin-top: 16px;
  margin-bottom: 12px;
  background: linear-gradient(135deg, var(--primary-dark), var(--primary-color));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.markdown-content :deep(p) {
  margin-bottom: 12px;
}

.markdown-content :deep(ul),
.markdown-content :deep(ol) {
  padding-left: 24px;
  margin-bottom: 12px;
}

.markdown-content :deep(li) {
  margin-bottom: 6px;
}

.markdown-content :deep(code) {
  background: rgba(74, 144, 226, 0.08);
  padding: 2px 8px;
  border-radius: var(--radius-small);
  font-family: 'JetBrains Mono', 'Fira Code', monospace;
  border: 1px solid var(--border-color-light);
}

.markdown-content :deep(pre) {
  background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
  color: #e2e8f0;
  padding: 18px;
  border-radius: var(--radius-base);
  overflow: auto;
}

.markdown-content :deep(strong) {
  color: var(--primary-color);
  font-weight: 600;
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

.form-unit {
  margin-left: 8px;
  color: var(--text-secondary);
}
</style>
