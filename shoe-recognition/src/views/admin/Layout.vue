<template>
  <div class="admin-layout">
    <aside class="admin-sidebar">
      <div class="sidebar-header">
        <el-icon :size="28">
          <Goods />
        </el-icon>
        <span class="sidebar-title">后台管理</span>
      </div>

      <el-menu :default-active="activeMenu" router class="sidebar-menu">
        <el-menu-item index="/admin/dashboard">
          <el-icon>
            <DataAnalysis />
          </el-icon>
          <span>数据看板</span>
        </el-menu-item>

        <el-menu-item index="/admin/models">
          <el-icon>
            <Cpu />
          </el-icon>
          <span>模型管理</span>
        </el-menu-item>

        <el-menu-item index="/admin/tasks">
          <el-icon>
            <Document />
          </el-icon>
          <span>识别任务</span>
        </el-menu-item>

        <el-menu-item index="/admin/suggestions">
          <el-icon>
            <ChatDotRound />
          </el-icon>
          <span>建议内容</span>
        </el-menu-item>

        <el-menu-item index="/admin/users">
          <el-icon>
            <User />
          </el-icon>
          <span>用户管理</span>
        </el-menu-item>

        <el-menu-item index="/admin/settings">
          <el-icon>
            <Setting />
          </el-icon>
          <span>系统设置</span>
        </el-menu-item>
      </el-menu>

      <div class="sidebar-footer">
        <el-button text @click="goHome">
          <el-icon>
            <Back />
          </el-icon>
          返回前台
        </el-button>
      </div>
    </aside>

    <div class="admin-main">
      <header class="admin-header">
        <div class="header-left">
          <h2>{{ pageTitle }}</h2>
        </div>
        <div class="header-right">
          <el-dropdown>
            <span class="user-dropdown">
              <el-avatar :size="32" :src="userStore.userInfo?.avatar_url">
                <el-icon>
                  <User />
                </el-icon>
              </el-avatar>
              <span>{{ userStore.userInfo?.nickname || userStore.userInfo?.username }}</span>
              <el-icon>
                <ArrowDown />
              </el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="goHome">返回前台</el-dropdown-item>
                <el-dropdown-item divided @click="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </header>

      <main class="admin-content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const activeMenu = computed(() => route.path)

const pageTitle = computed(() => route.meta.title || '后台管理')

const goHome = () => {
  router.push('/')
}

const logout = () => {
  userStore.logout()
  router.push('/')
}
</script>

<style scoped>
.admin-layout {
  display: flex;
  min-height: 100vh;
  background: var(--background-color);
}

.admin-sidebar {
  width: 240px;
  background: var(--white);
  box-shadow: var(--shadow-base);
  display: flex;
  flex-direction: column;
  position: fixed;
  left: 0;
  top: 0;
  bottom: 0;
  z-index: 100;
}

.sidebar-header {
  height: 60px;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 20px;
  border-bottom: 1px solid var(--border-color-light);
  color: var(--primary-color);
}

.sidebar-title {
  font-size: 18px;
  font-weight: 600;
}

.sidebar-menu {
  flex: 1;
  border: none;
  padding: 10px 0;
}

.sidebar-menu .el-menu-item {
  height: 50px;
  line-height: 50px;
  margin: 0 10px;
  border-radius: var(--radius-base);
}

.sidebar-menu .el-menu-item.is-active {
  background: var(--primary-lightest);
  color: var(--primary-color);
}

.sidebar-menu .el-menu-item:hover {
  background: var(--background-light);
}

.sidebar-footer {
  padding: 20px;
  border-top: 1px solid var(--border-color-light);
}

.admin-main {
  flex: 1;
  margin-left: 240px;
  display: flex;
  flex-direction: column;
}

.admin-header {
  height: 60px;
  background: var(--white);
  box-shadow: var(--shadow-light);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 30px;
  position: sticky;
  top: 0;
  z-index: 50;
}

.header-left h2 {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
}

.user-dropdown {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  padding: 5px 10px;
  border-radius: var(--radius-base);
  transition: var(--transition-base);
}

.user-dropdown:hover {
  background: var(--background-light);
}

.admin-content {
  flex: 1;
  padding: 30px;
  overflow-y: auto;
}
</style>
