<template>
  <header class="header">
    <div class="container header-content">
      <router-link to="/" class="logo">
        <div class="logo-icon">
          <el-icon :size="24">
            <Goods />
          </el-icon>
        </div>
        <span class="logo-text">智能鞋类识别系统</span>
      </router-link>

      <nav class="nav-menu">
        <router-link to="/" class="nav-item" exact-active-class="router-link-exact-active">
          <span class="nav-text">首页</span>
        </router-link>
        <router-link to="/upload" class="nav-item">
          <span class="nav-text">图像识别</span>
        </router-link>
        <router-link to="/community" class="nav-item">
          <span class="nav-text">社区</span>
        </router-link>
      </nav>

      <div class="header-right">
        <template v-if="userStore.isLoggedIn">
          <el-dropdown @command="handleCommand">
            <span class="user-info">
              <el-avatar :size="32" :src="userStore.userInfo.avatar_url">
                <el-icon>
                  <User />
                </el-icon>
              </el-avatar>
              <span class="username">{{ userStore.userInfo.nickname || userStore.userInfo.username }}</span>
              <el-icon class="arrow-icon">
                <ArrowDown />
              </el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="user">
                  <el-icon>
                    <User />
                  </el-icon>个人中心
                </el-dropdown-item>
                <el-dropdown-item command="admin" v-if="userStore.isAdmin">
                  <el-icon>
                    <Setting />
                  </el-icon>后台管理
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <el-icon>
                    <SwitchButton />
                  </el-icon>退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </template>
        <template v-else>
          <router-link to="/login" class="login-btn">登录</router-link>
          <router-link to="/register" class="register-btn">注册</router-link>
        </template>
      </div>
    </div>
  </header>
</template>

<script setup>
import { useUserStore } from '@/stores/user'
import { useRouter } from 'vue-router'

const userStore = useUserStore()
const router = useRouter()

const handleCommand = (command) => {
  if (command === 'logout') {
    userStore.logout()
    router.push('/')
  } else if (command === 'user') {
    router.push('/user')
  } else if (command === 'admin') {
    router.push('/admin')
  }
}
</script>

<style scoped>
.header {
  background: var(--glass-bg);
  backdrop-filter: var(--blur-heavy);
  -webkit-backdrop-filter: var(--blur-heavy);
  border-bottom: 1px solid var(--glass-border);
  position: sticky;
  top: 0;
  z-index: 100;
  transition: var(--transition-base);
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 64px;
}

.logo {
  display: flex;
  align-items: center;
  gap: 12px;
  color: var(--primary-color);
  font-size: 18px;
  font-weight: 600;
  transition: var(--transition-base);
}

.logo:hover {
  transform: scale(1.02);
}

.logo-icon {
  width: 40px;
  height: 40px;
  border-radius: var(--radius-base);
  background: var(--primary-gradient);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  box-shadow: 0 4px 12px rgba(74, 144, 226, 0.3);
  transition: var(--transition-base);
}

.logo:hover .logo-icon {
  box-shadow: 0 6px 20px rgba(74, 144, 226, 0.4);
  transform: translateY(-1px);
}

.logo-text {
  background: linear-gradient(135deg, var(--primary-dark), var(--primary-color), var(--primary-light));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  font-size: 17px;
  letter-spacing: 0.5px;
}

.nav-menu {
  display: flex;
  gap: 8px;
}

.nav-item {
  color: var(--text-regular);
  font-size: 14px;
  padding: 8px 18px;
  border-radius: var(--radius-base);
  position: relative;
  transition: var(--transition-base);
  overflow: hidden;
}

.nav-item::before {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: var(--radius-base);
  background: var(--primary-gradient-soft);
  opacity: 0;
  transition: var(--transition-base);
}

.nav-item:hover {
  color: var(--primary-color);
}

.nav-item:hover::before {
  opacity: 1;
}

.nav-text {
  position: relative;
  z-index: 1;
}

.nav-item.router-link-exact-active {
  color: var(--primary-color);
  font-weight: 600;
}

.nav-item.router-link-exact-active::before {
  opacity: 1;
}

.nav-item.router-link-exact-active::after {
  content: '';
  position: absolute;
  bottom: 4px;
  left: 50%;
  transform: translateX(-50%);
  width: 20px;
  height: 3px;
  background: var(--primary-gradient);
  border-radius: 2px;
  z-index: 1;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 6px 14px;
  border-radius: var(--radius-large);
  transition: var(--transition-base);
  background: transparent;
}

.user-info:hover {
  background: var(--primary-gradient-soft);
}

.arrow-icon {
  font-size: 12px;
  color: var(--text-secondary);
  transition: var(--transition-base);
}

.user-info:hover .arrow-icon {
  transform: rotate(180deg);
}

.username {
  color: var(--text-primary);
  font-size: 14px;
  font-weight: 500;
}

.login-btn,
.register-btn {
  padding: 8px 22px;
  border-radius: var(--radius-base);
  font-size: 14px;
  font-weight: 500;
  transition: var(--transition-base);
}

.login-btn {
  color: var(--primary-color);
  border: 1px solid var(--primary-lighter);
  background: transparent;
}

.login-btn:hover {
  background: var(--primary-gradient-soft);
  border-color: var(--primary-color);
  transform: translateY(-1px);
}

.register-btn {
  background: var(--primary-gradient);
  color: var(--white);
  box-shadow: 0 4px 12px rgba(74, 144, 226, 0.3);
}

.register-btn:hover {
  background: var(--primary-gradient-hover);
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(74, 144, 226, 0.4);
}
</style>
