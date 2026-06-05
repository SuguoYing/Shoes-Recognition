<template>
  <div class="community-page">
    <div class="container">
      <div class="page-header">
        <h1>
          <el-icon :size="32"><Share /></el-icon>
          社区分享
        </h1>
        <p class="subtitle">浏览所有用户公开的鞋子检测记录</p>
      </div>

      <div class="filter-section">
        <el-input
          v-model="keyword"
          placeholder="搜索鞋类或品牌"
          clearable
          @clear="handleSearch"
          @keyup.enter="handleSearch"
          style="width: 200px"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-select v-model="shoeTypeFilter" placeholder="鞋类类型" clearable @change="handleFilter">
          <el-option label="全部" value="" />
          <el-option label="运动鞋" value="运动鞋" />
          <el-option label="休闲鞋" value="休闲鞋" />
          <el-option label="皮鞋" value="皮鞋" />
          <el-option label="靴子" value="靴子" />
          <el-option label="凉鞋" value="凉鞋" />
          <el-option label="拖鞋" value="拖鞋" />
        </el-select>
        <el-select v-model="brandFilter" placeholder="品牌" clearable @change="handleFilter">
          <el-option label="全部" value="" />
          <el-option label="Nike" value="Nike" />
          <el-option label="Adidas" value="Adidas" />
          <el-option label="Puma" value="Puma" />
          <el-option label="New Balance" value="New Balance" />
          <el-option label="Converse" value="Converse" />
          <el-option label="Vans" value="Vans" />
        </el-select>
      </div>

      <div v-loading="loading" class="records-grid">
        <div 
          v-for="record in communityList" 
          :key="record.task_id" 
          class="record-card"
          @click="viewDetail(record.task_id)"
        >
          <div class="record-image">
            <img :src="record.thumbnail_url" :alt="record.primary_shoe?.shoe_type" />
            <div class="image-overlay">
              <el-icon :size="24"><View /></el-icon>
            </div>
          </div>
          <div class="record-info">
            <div class="record-header">
              <h4>{{ record.primary_shoe?.shoe_type || '未识别' }}</h4>
              <el-tag 
                v-if="record.primary_shoe?.dirt_level" 
                :type="getDirtLevelColor(record.primary_shoe.dirt_level)" 
                size="small"
              >
                {{ record.primary_shoe.dirt_level }}
              </el-tag>
            </div>
            <p v-if="record.primary_shoe?.brand">
              <el-icon><ShoppingBag /></el-icon>
              {{ record.primary_shoe.brand }}
            </p>
            <p v-if="record.primary_shoe?.material">
              <el-icon><Grid /></el-icon>
              {{ record.primary_shoe.material }}
            </p>
            <p v-if="record.primary_shoe?.color">
              <el-icon><Brush /></el-icon>
              {{ record.primary_shoe.color }}
            </p>
            <div class="user-info" v-if="record.user_info">
              <el-avatar :size="24" :src="record.user_info.avatar_url">
                <el-icon :size="14"><User /></el-icon>
              </el-avatar>
              <span class="username">{{ record.user_info.nickname || record.user_info.username }}</span>
            </div>
            <p class="record-time">{{ formatTime(record.created_at) }}</p>
          </div>
          <div class="record-footer">
            <div class="stat">
              <el-icon><Picture /></el-icon>
              <span>{{ record.total_shoes_detected }} 只鞋</span>
            </div>
            <el-button 
              v-if="record.primary_shoe?.instance_id"
              text 
              type="primary" 
              size="small" 
              @click.stop="viewAdvice(record.primary_shoe.instance_id)"
            >
              <el-icon><MagicStick /></el-icon>
              查看建议
            </el-button>
          </div>
        </div>

        <div v-if="!communityList.length && !loading" class="empty-state">
          <el-icon :size="60">
            <Share />
          </el-icon>
          <p>暂无公开的检测记录</p>
          <p class="hint">成为第一个分享的用户吧！</p>
        </div>
      </div>

      <div v-if="total > pageSize" class="pagination">
        <el-pagination 
          v-model:current-page="currentPage" 
          :page-size="pageSize" 
          :total="total"
          layout="prev, pager, next" 
          @current-change="handlePageChange" 
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import dayjs from 'dayjs'
import { getDirtLevelColor } from '@/constants/options'

const router = useRouter()
const userStore = useUserStore()

const communityList = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(12)
const total = ref(0)
const keyword = ref('')
const shoeTypeFilter = ref('')
const brandFilter = ref('')

onMounted(async () => {
  await loadCommunity()
})

const loadCommunity = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value,
    }
    if (shoeTypeFilter.value) {
      params.shoe_type = shoeTypeFilter.value
    }
    if (brandFilter.value) {
      params.brand = brandFilter.value
    }
    if (keyword.value) {
      params.keyword = keyword.value
    }

    const res = await userStore.getCommunity(params)
    communityList.value = res.data.items || []
    total.value = res.data.total || 0
  } catch (error) {
    console.error('加载社区数据失败:', error)
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

const handlePageChange = async (page) => {
  currentPage.value = page
  await loadCommunity()
}

const handleFilter = async () => {
  currentPage.value = 1
  await loadCommunity()
}

const handleSearch = async () => {
  currentPage.value = 1
  await loadCommunity()
}

const viewDetail = (taskId) => {
  if (taskId) {
    router.push(`/result/${taskId}`)
  }
}

const viewAdvice = (instanceId) => {
  if (instanceId) {
    router.push(`/advice/${instanceId}`)
  }
}

const formatTime = (time) => {
  return time ? dayjs(time).format('YYYY-MM-DD HH:mm') : ''
}
</script>

<style scoped>
.community-page {
  min-height: 100vh;
  padding: 40px 0;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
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
  margin: 0 0 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  letter-spacing: 1px;
}

.subtitle {
  font-size: 16px;
  color: var(--text-secondary);
  margin: 0;
}

.filter-section {
  display: flex;
  gap: 16px;
  margin-bottom: 32px;
  flex-wrap: wrap;
  justify-content: center;
  background: var(--glass-bg);
  backdrop-filter: var(--blur-glass);
  -webkit-backdrop-filter: var(--blur-glass);
  padding: 20px 24px;
  border-radius: var(--radius-large);
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-card);
}

.records-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 24px;
}

.record-card {
  background: var(--glass-bg);
  backdrop-filter: var(--blur-glass);
  -webkit-backdrop-filter: var(--blur-glass);
  border-radius: var(--radius-large);
  overflow: hidden;
  transition: var(--transition-smooth);
  cursor: pointer;
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-card);
}

.record-card:hover {
  transform: translateY(-6px);
  box-shadow: var(--shadow-card-hover);
  border-color: var(--primary-lighter);
}

.record-image {
  width: 100%;
  height: 200px;
  overflow: hidden;
  background: var(--background-light);
  position: relative;
}

.record-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.5s cubic-bezier(0.4, 0, 0.2, 1);
}

.record-card:hover .record-image img {
  transform: scale(1.08);
}

.image-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: linear-gradient(180deg, rgba(74, 144, 226, 0.1) 0%, rgba(74, 144, 226, 0.5) 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.3s ease;
  color: white;
}

.record-card:hover .image-overlay {
  opacity: 1;
}

.record-info {
  padding: 18px;
}

.record-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.record-info h4 {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.record-info p {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 8px 0;
  display: flex;
  align-items: center;
  gap: 6px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid var(--border-color-light);
}

.username {
  font-size: 14px;
  color: var(--text-secondary);
}

.record-time {
  font-size: 12px !important;
  color: var(--text-placeholder) !important;
  margin-top: 8px !important;
}

.record-footer {
  padding: 14px 18px;
  background: var(--primary-gradient-soft);
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-top: 1px solid var(--border-color-light);
}

.stat {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: var(--text-secondary);
}

.empty-state {
  grid-column: 1 / -1;
  text-align: center;
  padding: 80px 20px;
  color: var(--text-placeholder);
}

.empty-state p {
  margin-top: 15px;
  font-size: 16px;
}

.empty-state .hint {
  font-size: 14px;
  color: var(--text-secondary);
}

.pagination {
  display: flex;
  justify-content: center;
  margin-top: 48px;
}

@media (max-width: 768px) {
  .records-grid {
    grid-template-columns: 1fr;
  }

  .filter-section {
    flex-direction: column;
  }

  .filter-section :deep(.el-input),
  .filter-section :deep(.el-select) {
    width: 100% !important;
  }
}
</style>
