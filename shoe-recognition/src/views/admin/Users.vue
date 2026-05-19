<template>
  <div class="users-page">
    <div class="page-header">
      <h2>用户管理</h2>
      <el-input v-model="searchKeyword" placeholder="搜索用户名/邮箱/手机号" style="width: 300px" clearable
        @clear="loadUsers" @keyup.enter="loadUsers">
        <template #append>
          <el-button @click="loadUsers">
            <el-icon>
              <Search />
            </el-icon>
          </el-button>
        </template>
      </el-input>
    </div>

    <el-table :data="users" style="width: 100%" v-loading="loading">
      <el-table-column prop="user_id" label="ID" width="280">
        <template #default="{ row }">
          <el-tooltip :content="row.user_id" placement="top">
            <span class="id-text">{{ row.user_id?.substring(0, 8) }}...</span>
          </el-tooltip>
        </template>
      </el-table-column>
      <el-table-column prop="username" label="用户名" width="120" />
      <el-table-column prop="nickname" label="昵称" width="120">
        <template #default="{ row }">
          {{ row.nickname || '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="email" label="邮箱" width="180">
        <template #default="{ row }">
          {{ row.email || '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="phone" label="手机号" width="130">
        <template #default="{ row }">
          {{ row.phone || '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="role" label="角色" width="110">
        <template #default="{ row }">
          <el-tag :type="row.role === 3 ? 'danger' : row.role === 2 ? 'warning' : ''">
            {{ getRoleText(row.role) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="is_active" label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'danger'">
            {{ row.is_active ? '正常' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="注册时间" width="170">
        <template #default="{ row }">
          {{ formatDate(row.created_at) }}
        </template>
      </el-table-column>
      <el-table-column prop="last_login_at" label="最后登录" width="170">
        <template #default="{ row }">
          {{ formatDate(row.last_login_at) || '-' }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" size="small" text @click="showUserDetail(row)">
            详情
          </el-button>
          <el-button type="warning" size="small" text @click="showRoleDialog(row)">
            角色
          </el-button>
          <el-button v-if="row.is_active" type="danger" size="small" text
            @click="toggleUserStatus(row.user_id, false)">
            禁用
          </el-button>
          <el-button v-else type="success" size="small" text @click="toggleUserStatus(row.user_id, true)">
            启用
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <div class="pagination">
      <el-pagination v-model:current-page="currentPage" v-model:page-size="pageSize" :total="total"
        :page-sizes="[10, 20, 50, 100]" layout="total, sizes, prev, pager, next, jumper"
        @current-change="loadUsers" @size-change="loadUsers" />
    </div>

    <el-dialog v-model="showDetailDialog" title="用户详情" width="700px">
      <div class="user-detail" v-if="currentUser">
        <div class="detail-header">
          <el-avatar :size="80" :src="currentUser.avatar_url">
            <el-icon :size="40">
              <User />
            </el-icon>
          </el-avatar>
          <div class="detail-info">
            <h3>{{ currentUser.nickname || currentUser.username }}</h3>
            <p class="user-id">ID: {{ currentUser.user_id }}</p>
            <el-tag :type="currentUser.role === 3 ? 'danger' : currentUser.role === 2 ? 'warning' : ''">
              {{ getRoleText(currentUser.role) }}
            </el-tag>
          </div>
        </div>

        <el-divider />

        <div class="detail-section">
          <h4>基本信息</h4>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="用户名">{{ currentUser.username }}</el-descriptions-item>
            <el-descriptions-item label="昵称">{{ currentUser.nickname || '-' }}</el-descriptions-item>
            <el-descriptions-item label="邮箱">{{ currentUser.email || '-' }}</el-descriptions-item>
            <el-descriptions-item label="手机号">{{ currentUser.phone || '-' }}</el-descriptions-item>
            <el-descriptions-item label="状态">
              <el-tag :type="currentUser.is_active ? 'success' : 'danger'">
                {{ currentUser.is_active ? '正常' : '禁用' }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="注册时间">{{ formatDate(currentUser.created_at) }}</el-descriptions-item>
            <el-descriptions-item label="最后登录">{{ formatDate(currentUser.last_login_at) || '-' }}
            </el-descriptions-item>
          </el-descriptions>
        </div>

        <div class="detail-section" v-if="userStats">
          <h4>用户统计</h4>
          <div class="stats-grid">
            <div class="stat-item">
              <div class="stat-value">{{ userStats.total_detections || 0 }}</div>
              <div class="stat-label">检测次数</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ userStats.total_favorites || 0 }}</div>
              <div class="stat-label">收藏数量</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ userStats.corrections_submitted || 0 }}</div>
              <div class="stat-label">纠正提交</div>
            </div>
          </div>
        </div>

        <div class="detail-section">
          <h4>最近检测记录</h4>
          <el-table :data="userHistory" style="width: 100%" max-height="300" v-loading="historyLoading">
            <el-table-column prop="shoe_type" label="鞋型" width="100">
              <template #default="{ row }">
                {{ row.primary_shoe?.shoe_type || '-' }}
              </template>
            </el-table-column>
            <el-table-column prop="brand" label="品牌" width="100">
              <template #default="{ row }">
                {{ row.primary_shoe?.brand || '-' }}
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="80">
              <template #default="{ row }">
                <el-tag :type="getStatusType(row.status)" size="small">
                  {{ getStatusText(row.status) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="检测时间">
              <template #default="{ row }">
                {{ formatDate(row.created_at) }}
              </template>
            </el-table-column>
          </el-table>
          <div class="no-data" v-if="!historyLoading && userHistory.length === 0">
            暂无检测记录
          </div>
        </div>
      </div>
    </el-dialog>

    <el-dialog v-model="showRoleDialogVisible" title="修改用户角色" width="400px">
      <el-form :model="roleForm" label-width="80px">
        <el-form-item label="用户">
          <span>{{ currentUser?.username }}</span>
        </el-form-item>
        <el-form-item label="当前角色">
          <el-tag :type="currentUser?.role === 3 ? 'danger' : currentUser?.role === 2 ? 'warning' : ''">
            {{ getRoleText(currentUser?.role) }}
          </el-tag>
        </el-form-item>
        <el-form-item label="新角色">
          <el-select v-model="roleForm.role" placeholder="请选择角色">
            <el-option label="普通用户" :value="1" />
            <el-option label="管理员" :value="2" />
            <el-option label="超级管理员" :value="3" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showRoleDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="updateUserRole">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminApi } from '@/api/admin'

const users = ref([])
const searchKeyword = ref('')
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const loading = ref(false)

const showDetailDialog = ref(false)
const showRoleDialogVisible = ref(false)
const currentUser = ref(null)
const userStats = ref(null)
const userHistory = ref([])
const historyLoading = ref(false)

const roleForm = ref({
  role: 1
})

onMounted(async () => {
  await loadUsers()
})

const loadUsers = async () => {
  loading.value = true
  try {
    const res = await adminApi.getUsers({
      page: currentPage.value,
      page_size: pageSize.value,
      keyword: searchKeyword.value
    })
    users.value = res.data?.items || res.data?.list || []
    total.value = res.data?.total || 0
  } catch (error) {
    ElMessage.error('加载用户列表失败')
  } finally {
    loading.value = false
  }
}

const showUserDetail = async (user) => {
  currentUser.value = user
  showDetailDialog.value = true
  userStats.value = user.stats || null

  historyLoading.value = true
  try {
    const res = await adminApi.getUserDetectionHistory(user.user_id, {
      page: 1,
      page_size: 5
    })
    userHistory.value = res.data?.items || []
  } catch (error) {
    console.error('加载用户历史失败:', error)
    userHistory.value = []
  } finally {
    historyLoading.value = false
  }
}

const showRoleDialog = (user) => {
  currentUser.value = user
  roleForm.value.role = user.role
  showRoleDialogVisible.value = true
}

const updateUserRole = async () => {
  try {
    await adminApi.updateUserRole(currentUser.value.user_id, {
      role: roleForm.value.role
    })
    ElMessage.success('角色更新成功')
    showRoleDialogVisible.value = false
    await loadUsers()
  } catch (error) {
    ElMessage.error('角色更新失败')
  }
}

const toggleUserStatus = async (userId, isActive) => {
  try {
    const action = isActive ? '启用' : '禁用'
    await ElMessageBox.confirm(`确定${action}此用户吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    await adminApi.updateUserStatus(userId, { is_active: isActive })
    ElMessage.success(`${action}成功`)
    await loadUsers()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

const getRoleText = (role) => {
  const roleMap = {
    1: '普通用户',
    2: '管理员',
    3: '超级管理员'
  }
  return roleMap[role] || '未知'
}

const getStatusType = (status) => {
  const typeMap = {
    'completed': 'success',
    'processing': 'warning',
    'pending': 'info',
    'failed': 'danger'
  }
  return typeMap[status] || 'info'
}

const getStatusText = (status) => {
  const textMap = {
    'completed': '已完成',
    'processing': '处理中',
    'pending': '等待中',
    'failed': '失败'
  }
  return textMap[status] || status
}

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return d.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}
</script>

<style scoped>
.users-page {
  background: var(--glass-bg);
  backdrop-filter: var(--blur-glass);
  -webkit-backdrop-filter: var(--blur-glass);
  padding: 28px;
  border-radius: var(--radius-xl);
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-card);
  transition: var(--transition-smooth);
  position: relative;
  overflow: hidden;
}

.users-page::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: var(--primary-gradient);
  border-radius: var(--radius-xl) var(--radius-xl) 0 0;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 28px;
}

.page-header h2 {
  font-size: 20px;
  font-weight: 700;
  background: linear-gradient(135deg, var(--primary-dark), var(--primary-color));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.page-header :deep(.el-input) {
  border-radius: var(--radius-base);
}

.page-header :deep(.el-input-group__append) {
  border-radius: 0 var(--radius-base) var(--radius-base) 0;
}

.id-text {
  font-family: monospace;
  font-size: 12px;
  color: var(--text-secondary);
}

.pagination {
  margin-top: 24px;
  display: flex;
  justify-content: center;
}

.user-detail {
  padding: 10px 0;
}

.detail-header {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 20px;
  padding: 20px;
  background: var(--primary-gradient-soft);
  border-radius: var(--radius-large);
  border: 1px solid var(--border-color-light);
}

.detail-info h3 {
  font-size: 20px;
  font-weight: 600;
  margin: 0 0 8px 0;
  background: linear-gradient(135deg, var(--primary-dark), var(--primary-color));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.user-id {
  font-size: 12px;
  color: var(--text-secondary);
  margin: 0 0 8px 0;
}

.detail-section {
  margin-bottom: 25px;
}

.detail-section h4 {
  font-size: 15px;
  font-weight: 600;
  background: linear-gradient(135deg, var(--primary-dark), var(--primary-color));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin: 0 0 15px 0;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.stat-item {
  background: var(--primary-gradient-soft);
  padding: 22px;
  border-radius: var(--radius-large);
  text-align: center;
  border: 1px solid var(--border-color-light);
  transition: var(--transition-base);
}

.stat-item:hover {
  transform: translateY(-3px);
  box-shadow: var(--shadow-light);
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  background: linear-gradient(135deg, var(--primary-dark), var(--primary-color));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.stat-label {
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 6px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  font-weight: 500;
}

.no-data {
  text-align: center;
  color: var(--text-placeholder);
  padding: 30px 0;
}
</style>
