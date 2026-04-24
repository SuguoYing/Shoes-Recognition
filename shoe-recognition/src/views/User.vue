<template>
  <div class="user-page">
    <div class="container">
      <div class="user-container">
        <div class="sidebar">
          <div class="user-info">
            <div class="avatar-upload" @click="triggerAvatarUpload">
              <el-avatar :size="80" :src="userStore.userInfo.avatar_url">
                <el-icon :size="40">
                  <User />
                </el-icon>
              </el-avatar>
              <div class="avatar-overlay">
                <el-icon><Camera /></el-icon>
              </div>
            </div>
            <input ref="avatarInput" type="file" accept="image/*" style="display: none" @change="handleAvatarChange" />
            <h3>{{ userStore.userInfo.nickname || userStore.userInfo.username }}</h3>
            <p class="user-email">{{ userStore.userInfo.email }}</p>
          </div>

          <div class="user-stats">
            <div class="stat-item">
              <span class="stat-value">{{ userStore.userStats.total_detections || 0 }}</span>
              <span class="stat-label">检测次数</span>
            </div>
            <div class="stat-item">
              <span class="stat-value">{{ userStore.userStats.total_favorites || 0 }}</span>
              <span class="stat-label">收藏数量</span>
            </div>
            <div class="stat-item">
              <span class="stat-value">{{ userStore.userStats.corrections_submitted || 0 }}</span>
              <span class="stat-label">纠正提交</span>
            </div>
          </div>

          <el-menu :default-active="activeMenu" @select="handleMenuSelect">
            <el-menu-item index="history">
              <el-icon>
                <Clock />
              </el-icon>
              <span>检测历史</span>
            </el-menu-item>
            <el-menu-item index="favorites">
              <el-icon>
                <Star />
              </el-icon>
              <span>我的收藏</span>
            </el-menu-item>
            <el-menu-item index="settings">
              <el-icon>
                <Setting />
              </el-icon>
              <span>个人设置</span>
            </el-menu-item>
            <el-menu-item index="password">
              <el-icon>
                <Lock />
              </el-icon>
              <span>修改密码</span>
            </el-menu-item>
          </el-menu>
        </div>

        <div class="main-content">
          <div v-if="activeMenu === 'history'" class="content-section">
            <div class="section-header">
              <h2>检测历史</h2>
              <div class="filter-section">
                <el-date-picker v-model="dateRange" type="daterange" range-separator="至" start-placeholder="开始日期"
                  end-placeholder="结束日期" value-format="YYYY-MM-DD" @change="handleDateChange" />
                <el-select v-model="statusFilter" placeholder="状态筛选" clearable @change="handleStatusChange">
                  <el-option label="全部" value="" />
                  <el-option label="已完成" value="completed" />
                  <el-option label="处理中" value="processing" />
                  <el-option label="失败" value="failed" />
                </el-select>
              </div>
            </div>

            <div v-loading="historyLoading" class="records-grid">
              <div v-for="record in userStore.historyList" :key="record.task_id" class="record-card"
                @click="viewDetail(record.task_id)">
                <div class="record-image">
                  <img :src="record.thumbnail_url" :alt="record.primary_shoe?.shoe_type" />
                </div>
                <div class="record-info">
                  <h4>{{ record.primary_shoe?.shoe_type || '未识别' }}</h4>
                  <p v-if="record.primary_shoe?.brand">品牌: {{ record.primary_shoe.brand }}</p>
                  <p v-if="record.primary_shoe?.confidence" class="confidence">
                    置信度: {{ (record.primary_shoe.confidence * 100).toFixed(0) }}%
                  </p>
                  <p class="record-time">{{ formatTime(record.created_at) }}</p>
                </div>
                <div class="record-actions">
                  <el-button 
                    text 
                    :type="isFavorited(record.primary_shoe?.instance_id) ? 'warning' : 'primary'" 
                    size="small" 
                    @click.stop="toggleFavorite(record)"
                  >
                    <el-icon>
                      <component :is="isFavorited(record.primary_shoe?.instance_id) ? 'StarFilled' : 'Star'" />
                    </el-icon>
                    {{ isFavorited(record.primary_shoe?.instance_id) ? '已收藏' : '收藏' }}
                  </el-button>
                </div>
                <div class="record-status">
                  <el-tag :type="getStatusType(record.status)" size="small">
                    {{ getStatusText(record.status) }}
                  </el-tag>
                </div>
              </div>

              <div v-if="!userStore.historyList.length && !historyLoading" class="empty-state">
                <el-icon :size="60">
                  <Clock />
                </el-icon>
                <p>暂无检测记录</p>
              </div>
            </div>

            <div v-if="userStore.historyTotal > pageSize" class="pagination">
              <el-pagination v-model:current-page="currentPage" :page-size="pageSize" :total="userStore.historyTotal"
                layout="prev, pager, next" @current-change="handlePageChange" />
            </div>
          </div>

          <div v-if="activeMenu === 'favorites'" class="content-section">
            <div class="section-header">
              <h2>我的收藏</h2>
            </div>

            <div v-loading="favoritesLoading" class="records-grid">
              <div v-for="item in userStore.favoritesList" :key="item.favorite_id" class="record-card"
                @click="viewDetail(item.instance_id)">
                <div class="record-image">
                  <img :src="item.shoe_info?.thumbnail_url" :alt="item.shoe_info?.shoe_type" />
                </div>
                <div class="record-info">
                  <h4>{{ item.shoe_info?.shoe_type || '未识别' }}</h4>
                  <p v-if="item.shoe_info?.brand">品牌: {{ item.shoe_info.brand }}</p>
                  <p v-if="item.shoe_info?.material">材质: {{ item.shoe_info.material }}</p>
                  <p v-if="item.remark" class="remark">备注: {{ item.remark }}</p>
                  <p class="record-time">{{ formatTime(item.created_at) }}</p>
                </div>
                <div class="record-actions">
                  <el-button text type="primary" size="small" @click.stop="editRemark(item)">
                    编辑备注
                  </el-button>
                  <el-button text type="danger" size="small" @click.stop="removeFavorite(item.favorite_id)">
                    取消收藏
                  </el-button>
                </div>
              </div>

              <div v-if="!userStore.favoritesList.length && !favoritesLoading" class="empty-state">
                <el-icon :size="60">
                  <Star />
                </el-icon>
                <p>暂无收藏</p>
              </div>
            </div>

            <div v-if="userStore.favoritesTotal > pageSize" class="pagination">
              <el-pagination v-model:current-page="favoritesPage" :page-size="pageSize"
                :total="userStore.favoritesTotal" layout="prev, pager, next" @current-change="handleFavoritesPageChange" />
            </div>
          </div>

          <div v-if="activeMenu === 'settings'" class="content-section">
            <div class="section-header">
              <h2>个人设置</h2>
            </div>

            <el-form :model="settingsForm" label-width="100px" class="settings-form">
              <el-form-item label="用户名">
                <el-input v-model="userStore.userInfo.username" disabled />
              </el-form-item>
              <el-form-item label="昵称">
                <el-input v-model="settingsForm.nickname" placeholder="请输入昵称" />
              </el-form-item>
              <el-form-item label="邮箱">
                <el-input v-model="userStore.userInfo.email" disabled />
              </el-form-item>
              <el-form-item label="手机号">
                <el-input v-model="settingsForm.phone" placeholder="请输入手机号" />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" :loading="settingsLoading" @click="saveSettings">保存</el-button>
              </el-form-item>
            </el-form>
          </div>

          <div v-if="activeMenu === 'password'" class="content-section">
            <div class="section-header">
              <h2>修改密码</h2>
            </div>

            <el-form ref="passwordFormRef" :model="passwordForm" :rules="passwordRules" label-width="100px"
              class="settings-form">
              <el-form-item label="当前密码" prop="old_password">
                <el-input v-model="passwordForm.old_password" type="password" placeholder="请输入当前密码" show-password />
              </el-form-item>
              <el-form-item label="新密码" prop="new_password">
                <el-input v-model="passwordForm.new_password" type="password" placeholder="请输入新密码(至少8位，含字母和数字)"
                  show-password />
              </el-form-item>
              <el-form-item label="确认密码" prop="confirm_password">
                <el-input v-model="passwordForm.confirm_password" type="password" placeholder="请再次输入新密码"
                  show-password />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" :loading="passwordLoading" @click="changePassword">修改密码</el-button>
              </el-form-item>
            </el-form>
          </div>
        </div>
      </div>
    </div>

    <el-dialog v-model="remarkDialogVisible" title="编辑备注" width="400px">
      <el-input v-model="editRemarkForm.remark" type="textarea" :rows="3" placeholder="请输入备注" />
      <template #footer>
        <el-button @click="remarkDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="remarkLoading" @click="saveRemark">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '@/stores/user'
import dayjs from 'dayjs'

const router = useRouter()
const userStore = useUserStore()
const activeMenu = ref('history')
const currentPage = ref(1)
const favoritesPage = ref(1)
const pageSize = ref(12)
const dateRange = ref([])
const statusFilter = ref('')
const settingsLoading = ref(false)
const historyLoading = ref(false)
const favoritesLoading = ref(false)
const remarkLoading = ref(false)

const settingsForm = ref({
  nickname: '',
  phone: ''
})

const passwordFormRef = ref(null)
const passwordLoading = ref(false)
const passwordForm = ref({
  old_password: '',
  new_password: '',
  confirm_password: ''
})

const avatarInput = ref(null)
const remarkDialogVisible = ref(false)
const editRemarkForm = ref({
  favoriteId: '',
  remark: ''
})

const totalPages = computed(() => userStore.historyTotalPages || Math.ceil(userStore.historyTotal / pageSize.value))

const validatePassword = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请输入新密码'))
  } else if (value.length < 8) {
    callback(new Error('密码长度至少8位'))
  } else if (!/[a-zA-Z]/.test(value)) {
    callback(new Error('密码必须包含字母'))
  } else if (!/[0-9]/.test(value)) {
    callback(new Error('密码必须包含数字'))
  } else {
    callback()
  }
}

const validateConfirmPassword = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请再次输入新密码'))
  } else if (value !== passwordForm.value.new_password) {
    callback(new Error('两次输入密码不一致'))
  } else {
    callback()
  }
}

const passwordRules = {
  old_password: [
    { required: true, message: '请输入当前密码', trigger: 'blur' }
  ],
  new_password: [
    { required: true, validator: validatePassword, trigger: 'blur' }
  ],
  confirm_password: [
    { required: true, validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

onMounted(async () => {
  await loadData()
})

const loadData = async () => {
  try {
    await userStore.getProfile()
    settingsForm.value = {
      nickname: userStore.userInfo.nickname || '',
      phone: userStore.userInfo.phone || ''
    }
    await loadHistory()
    await loadFavorites()
  } catch (error) {
    console.error('加载数据失败:', error)
    ElMessage.error('加载数据失败')
  }
}

const handleMenuSelect = async (index) => {
  activeMenu.value = index
  if (index === 'history') {
    await loadHistory()
  } else if (index === 'favorites') {
    await loadFavorites()
  }
}

const loadHistory = async () => {
  historyLoading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value
    }

    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }

    if (statusFilter.value) {
      params.status = statusFilter.value
    }

    await userStore.getHistory(params)
  } catch (error) {
    console.error('加载历史记录失败:', error)
  } finally {
    historyLoading.value = false
  }
}

const loadFavorites = async () => {
  favoritesLoading.value = true
  try {
    await userStore.getFavorites({ page: favoritesPage.value, page_size: pageSize.value })
  } catch (error) {
    console.error('加载收藏列表失败:', error)
  } finally {
    favoritesLoading.value = false
  }
}

const handlePageChange = async (page) => {
  currentPage.value = page
  await loadHistory()
}

const handleFavoritesPageChange = async (page) => {
  favoritesPage.value = page
  await loadFavorites()
}

const handleDateChange = async () => {
  currentPage.value = 1
  await loadHistory()
}

const handleStatusChange = async () => {
  currentPage.value = 1
  await loadHistory()
}

const viewDetail = (taskId) => {
  if (taskId) {
    router.push(`/result/${taskId}`)
  }
}

const triggerAvatarUpload = () => {
  avatarInput.value?.click()
}

const handleAvatarChange = async (event) => {
  const file = event.target.files?.[0]
  if (!file) return

  if (file.size > 2 * 1024 * 1024) {
    ElMessage.warning('头像文件不能超过2MB')
    return
  }

  const allowedTypes = ['image/jpeg', 'image/png', 'image/jpg']
  if (!allowedTypes.includes(file.type)) {
    ElMessage.warning('仅支持jpg/png格式')
    return
  }

  try {
    const formData = new FormData()
    formData.append('avatar', file)
    await userStore.uploadAvatar(formData)
  } catch (error) {
    ElMessage.error('头像上传失败')
  } finally {
    event.target.value = ''
  }
}

const editRemark = (item) => {
  editRemarkForm.value = {
    favoriteId: item.favorite_id,
    remark: item.remark || ''
  }
  remarkDialogVisible.value = true
}

const saveRemark = async () => {
  remarkLoading.value = true
  try {
    await userStore.updateFavoriteRemark(editRemarkForm.value.favoriteId, {
      remark: editRemarkForm.value.remark
    })
    remarkDialogVisible.value = false
  } catch (error) {
    ElMessage.error('保存失败')
  } finally {
    remarkLoading.value = false
  }
}

const removeFavorite = async (favoriteId) => {
  try {
    await ElMessageBox.confirm('确定要取消收藏吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await userStore.removeFavorite(favoriteId)
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

const saveSettings = async () => {
  settingsLoading.value = true
  try {
    await userStore.updateProfile({
      nickname: settingsForm.value.nickname,
      phone: settingsForm.value.phone
    })
  } catch (error) {
    ElMessage.error('保存失败')
  } finally {
    settingsLoading.value = false
  }
}

const changePassword = async () => {
  if (!passwordFormRef.value) return

  await passwordFormRef.value.validate(async (valid) => {
    if (valid) {
      passwordLoading.value = true
      try {
        await userStore.updatePassword({
          old_password: passwordForm.value.old_password,
          new_password: passwordForm.value.new_password
        })
        passwordForm.value = {
          old_password: '',
          new_password: '',
          confirm_password: ''
        }
        passwordFormRef.value?.resetFields()
      } catch (error) {
        console.error('修改密码失败:', error)
      } finally {
        passwordLoading.value = false
      }
    }
  })
}

const formatTime = (time) => {
  return time ? dayjs(time).format('YYYY-MM-DD HH:mm') : ''
}

const getStatusType = (status) => {
  const typeMap = {
    'pending': 'info',
    'processing': 'warning',
    'completed': 'success',
    'failed': 'danger'
  }
  return typeMap[status] || 'info'
}

const getStatusText = (status) => {
  const textMap = {
    'pending': '等待中',
    'processing': '处理中',
    'completed': '已完成',
    'failed': '失败'
  }
  return textMap[status] || '未知'
}

// 检查是否已收藏
const isFavorited = (instanceId) => {
  if (!instanceId) {
    console.log('isFavorited: instanceId is empty')
    return false
  }
  const result = userStore.favoritesList.some(f => {
    const match = f.instance_id === instanceId
    console.log(`Checking: f.instance_id=${f.instance_id}, target=${instanceId}, match=${match}`)
    return match
  })
  console.log(`isFavorited(${instanceId}): ${result}, favoritesList length: ${userStore.favoritesList.length}`)
  return result
}

// 切换收藏状态
const toggleFavorite = async (record) => {
  if (!record.primary_shoe || !record.primary_shoe.instance_id) {
    ElMessage.warning('暂无识别结果，无法收藏')
    return
  }
  
  const instanceId = record.primary_shoe.instance_id
  const favorited = isFavorited(instanceId)
  
  if (favorited) {
    // 取消收藏
    const favorite = userStore.favoritesList.find(f => f.instance_id === instanceId)
    if (favorite) {
      try {
        await ElMessageBox.confirm('确定要取消收藏吗？', '提示', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })
        await userStore.removeFavorite(favorite.favorite_id)
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error('操作失败')
        }
      }
    }
  } else {
    // 添加收藏
    try {
      await userStore.addFavorite({
        instance_id: instanceId,
        remark: ''
      })
    } catch (error) {
      ElMessage.error('收藏失败')
    }
  }
}
</script>

<style scoped>
.user-page {
  min-height: 100vh;
  background: var(--background-light);
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 40px 20px;
}

.user-container {
  display: flex;
  gap: 30px;
  min-height: calc(100vh - 120px);
}

.sidebar {
  width: 280px;
  background: var(--white);
  border-radius: var(--radius-base);
  padding: 30px;
  box-shadow: var(--shadow-light);
  height: fit-content;
  position: sticky;
  top: 20px;
}

.user-info {
  text-align: center;
  padding-bottom: 20px;
  border-bottom: 1px solid var(--border-color);
  margin-bottom: 20px;
}

.avatar-upload {
  position: relative;
  display: inline-block;
  cursor: pointer;
}

.avatar-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.3s;
  color: white;
}

.avatar-upload:hover .avatar-overlay {
  opacity: 1;
}

.user-info h3 {
  margin: 15px 0 5px;
  font-size: 18px;
  color: var(--text-primary);
}

.user-email {
  font-size: 14px;
  color: var(--text-secondary);
}

.user-stats {
  display: flex;
  justify-content: space-around;
  padding: 15px 0;
  border-bottom: 1px solid var(--border-color);
  margin-bottom: 20px;
}

.stat-item {
  text-align: center;
}

.stat-value {
  display: block;
  font-size: 24px;
  font-weight: 600;
  color: var(--primary-color);
}

.stat-label {
  font-size: 12px;
  color: var(--text-secondary);
}

.sidebar :deep(.el-menu) {
  border: none;
}

.sidebar :deep(.el-menu-item) {
  height: 50px;
  line-height: 50px;
  border-radius: var(--radius-base);
  margin-bottom: 5px;
}

.sidebar :deep(.el-menu-item:hover) {
  background: var(--background-light);
}

.sidebar :deep(.el-menu-item.is-active) {
  background: var(--primary-color);
  color: var(--white);
}

.main-content {
  flex: 1;
  background: var(--white);
  border-radius: var(--radius-base);
  padding: 30px;
  box-shadow: var(--shadow-light);
}

.content-section {
  min-height: 500px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 1px solid var(--border-color);
  flex-wrap: wrap;
  gap: 15px;
}

.section-header h2 {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.filter-section {
  display: flex;
  gap: 15px;
  flex-wrap: wrap;
}

.records-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
}

.record-card {
  background: var(--background-light);
  border-radius: var(--radius-base);
  overflow: hidden;
  transition: var(--transition-base);
  cursor: pointer;
}

.record-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-base);
}

.record-image {
  width: 100%;
  height: 180px;
  overflow: hidden;
  background: var(--white);
}

.record-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.record-info {
  padding: 15px;
}

.record-info h4 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 10px;
}

.record-info p {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 5px 0;
}

.record-info .confidence {
  color: var(--primary-color);
}

.record-info .remark {
  color: var(--text-secondary);
  font-style: italic;
}

.record-time {
  font-size: 12px !important;
  color: var(--text-placeholder) !important;
  margin-top: 10px !important;
}

.record-status {
  padding: 0 15px 15px;
}

.record-actions {
  padding: 0 15px 15px;
  display: flex;
  gap: 10px;
}

.empty-state {
  grid-column: 1 / -1;
  text-align: center;
  padding: 60px 20px;
  color: var(--text-placeholder);
}

.empty-state p {
  margin-top: 15px;
  font-size: 14px;
}

.pagination {
  display: flex;
  justify-content: center;
  margin-top: 30px;
}

.settings-form {
  max-width: 500px;
}

@media (max-width: 768px) {
  .user-container {
    flex-direction: column;
  }

  .sidebar {
    width: 100%;
    position: static;
  }

  .records-grid {
    grid-template-columns: 1fr;
  }

  .filter-section {
    width: 100%;
  }

  .filter-section :deep(.el-date-editor) {
    width: 100%;
  }
}
</style>
