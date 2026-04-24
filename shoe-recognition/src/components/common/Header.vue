<template>
  <header class="header">
    <div class="container header-content">
      <router-link to="/" class="logo">
        <el-icon :size="28">
          <Goods />
        </el-icon>
        <span class="logo-text">智能鞋类识别系统</span>
      </router-link>

      <nav class="nav-menu">
        <router-link to="/" class="nav-item" exact-active-class="router-link-exact-active">首页</router-link>
        <router-link to="/upload" class="nav-item">图像识别</router-link>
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
              <el-icon>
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
  background: var(--white);
  box-shadow: var(--shadow-light);
  position: sticky;
  top: 0;
  z-index: 100;
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
}

.logo {
  display: flex;
  align-items: center;
  gap: 10px;
  color: var(--primary-color);
  font-size: 18px;
  font-weight: 600;
}

.logo-text {
  background: linear-gradient(135deg, var(--primary-color), var(--primary-light));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.nav-menu {
  display: flex;
  gap: 30px;
}

.nav-item {
  color: var(--text-regular);
  font-size: 15px;
  padding: 8px 0;
  position: relative;
  transition: var(--transition-base);
}

.nav-item:hover {
  color: var(--primary-color);
}

.nav-item.router-link-active,
.nav-item.router-link-exact-active {
  color: var(--primary-color);
  font-weight: 500;
}

.nav-item.router-link-active::after,
.nav-item.router-link-exact-active::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: var(--primary-color);
  border-radius: 1px;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 15px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 5px 10px;
  border-radius: var(--radius-base);
  transition: var(--transition-base);
}

.user-info:hover {
  background: var(--background-light);
}

.username {
  color: var(--text-primary);
  font-size: 14px;
}

.login-btn,
.register-btn {
  padding: 8px 20px;
  border-radius: var(--radius-base);
  font-size: 14px;
  transition: var(--transition-base);
}

.login-btn {
  color: var(--primary-color);
  border: 1px solid var(--primary-color);
}

.login-btn:hover {
  background: var(--primary-lightest);
}

.register-btn {
  background: linear-gradient(135deg, var(--primary-color), var(--primary-light));
  color: var(--white);
}

.register-btn:hover {
  background: linear-gradient(135deg, var(--primary-dark), var(--primary-color));
  transform: translateY(-1px);
}
</style>
