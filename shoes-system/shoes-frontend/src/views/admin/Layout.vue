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
  background-image:
    radial-gradient(ellipse at 10% 90%, rgba(74, 144, 226, 0.06) 0%, transparent 50%),
    radial-gradient(ellipse at 90% 10%, rgba(127, 172, 240, 0.05) 0%, transparent 50%);
  background-attachment: fixed;
}

.admin-sidebar {
  width: 240px;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.95) 0%, rgba(248, 250, 252, 0.92) 100%);
  backdrop-filter: var(--blur-heavy);
  -webkit-backdrop-filter: var(--blur-heavy);
  box-shadow: 4px 0 24px rgba(74, 144, 226, 0.08), 2px 0 8px rgba(0, 0, 0, 0.03);
  display: flex;
  flex-direction: column;
  position: fixed;
  left: 0;
  top: 0;
  bottom: 0;
  z-index: 100;
  border-right: 1px solid rgba(74, 144, 226, 0.06);
}

.sidebar-header {
  height: 64px;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 20px;
  border-bottom: 1px solid rgba(74, 144, 226, 0.08);
  background: linear-gradient(135deg, rgba(74, 144, 226, 0.06) 0%, rgba(127, 172, 240, 0.03) 100%);
}

.sidebar-header .el-icon {
  background: var(--primary-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.sidebar-title {
  font-size: 18px;
  font-weight: 700;
  background: linear-gradient(135deg, var(--primary-dark), var(--primary-color));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: 0.5px;
}

.sidebar-menu {
  flex: 1;
  border: none;
  padding: 12px 0;
  background: transparent;
}

.sidebar-menu .el-menu-item {
  height: 48px;
  line-height: 48px;
  margin: 2px 10px;
  border-radius: var(--radius-base);
  transition: var(--transition-base);
  position: relative;
  overflow: hidden;
}

.sidebar-menu .el-menu-item::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  width: 3px;
  height: 100%;
  background: var(--primary-gradient);
  border-radius: 0 4px 4px 0;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.sidebar-menu .el-menu-item.is-active {
  background: linear-gradient(90deg, rgba(74, 144, 226, 0.1) 0%, rgba(74, 144, 226, 0.04) 100%);
  color: var(--primary-color);
  font-weight: 500;
}

.sidebar-menu .el-menu-item.is-active::before {
  opacity: 1;
}

.sidebar-menu .el-menu-item:hover {
  background: linear-gradient(90deg, rgba(74, 144, 226, 0.06) 0%, rgba(74, 144, 226, 0.02) 100%);
  color: var(--primary-color);
}

.sidebar-footer {
  padding: 16px 20px;
  border-top: 1px solid rgba(74, 144, 226, 0.08);
}

.sidebar-footer .el-button {
  width: 100%;
  border-radius: var(--radius-base);
  transition: var(--transition-base);
}

.sidebar-footer .el-button:hover {
  background: linear-gradient(135deg, rgba(74, 144, 226, 0.08) 0%, rgba(127, 172, 240, 0.04) 100%);
  color: var(--primary-color);
}

.admin-main {
  flex: 1;
  margin-left: 240px;
  display: flex;
  flex-direction: column;
}

.admin-header {
  height: 64px;
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: var(--blur-glass);
  -webkit-backdrop-filter: var(--blur-glass);
  box-shadow: 0 2px 16px rgba(74, 144, 226, 0.06), 0 1px 4px rgba(0, 0, 0, 0.03);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 30px;
  position: sticky;
  top: 0;
  z-index: 50;
  border-bottom: 1px solid rgba(74, 144, 226, 0.06);
}

.header-left h2 {
  font-size: 20px;
  font-weight: 700;
  background: linear-gradient(135deg, var(--primary-dark), var(--primary-color));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.user-dropdown {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  padding: 6px 14px;
  border-radius: var(--radius-large);
  transition: var(--transition-base);
  border: 1px solid transparent;
}

.user-dropdown:hover {
  background: linear-gradient(135deg, rgba(74, 144, 226, 0.06) 0%, rgba(127, 172, 240, 0.03) 100%);
  border-color: rgba(74, 144, 226, 0.1);
}

.admin-content {
  flex: 1;
  padding: 30px;
  overflow-y: auto;
}
</style>
