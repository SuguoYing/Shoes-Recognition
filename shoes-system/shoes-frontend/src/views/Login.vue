<template>
  <div class="login-page">
    <div class="back-btn" @click="router.push('/')">
      <el-icon :size="24"><ArrowLeft /></el-icon>
      <span>返回</span>
    </div>
    <div class="login-container">
      <div class="login-left">
        <div class="brand">
          <el-icon :size="40">
            <Goods />
          </el-icon>
          <h1>智能鞋类识别系统</h1>
        </div>
        <p class="slogan">让洗护更简单，让生活更美好</p>
        <div class="features">
          <div class="feature-item">
            <el-icon>
              <Check />
            </el-icon>
            <span>AI智能识别</span>
          </div>
          <div class="feature-item">
            <el-icon>
              <Check />
            </el-icon>
            <span>专业洗涤建议</span>
          </div>
          <div class="feature-item">
            <el-icon>
              <Check />
            </el-icon>
            <span>个性化洗护方案</span>
          </div>
        </div>
      </div>

      <div class="login-right">
        <div class="login-form-container">
          <h2>登录</h2>
          <p class="login-tip">欢迎回来，请登录您的账号</p>

          <el-form ref="loginFormRef" :model="loginForm" :rules="loginRules" class="login-form">
            <el-form-item prop="account">
              <el-input v-model="loginForm.account" placeholder="请输入用户名或邮箱" size="large" prefix-icon="User" />
            </el-form-item>

            <el-form-item prop="password">
              <el-input v-model="loginForm.password" type="password" placeholder="请输入密码" size="large" prefix-icon="Lock"
                show-password @keyup.enter="handleLogin" />
            </el-form-item>

            <el-form-item>
              <div class="form-options">
                <el-checkbox v-model="rememberMe">记住密码</el-checkbox>
                <el-button text type="primary" @click="showResetDialog">忘记密码</el-button>
              </div>
            </el-form-item>

            <el-form-item>
              <el-button type="primary" size="large" class="login-btn" :loading="loading" @click="handleLogin">
                登录
              </el-button>
            </el-form-item>
          </el-form>

          <div class="login-footer">
            <span>还没有账号？</span>
            <router-link to="/register" class="register-link">立即注册</router-link>
          </div>
        </div>
      </div>
    </div>

    <el-dialog v-model="resetDialogVisible" title="重置密码" width="400px">
      <el-form ref="resetFormRef" :model="resetForm" :rules="resetRules">
        <el-form-item prop="email">
          <el-input v-model="resetForm.email" placeholder="请输入注册邮箱" prefix-icon="Message" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="resetDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="resetLoading" @click="handleResetPassword">发送重置链接</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const loginFormRef = ref(null)
const resetFormRef = ref(null)
const loading = ref(false)
const resetLoading = ref(false)
const rememberMe = ref(false)
const resetDialogVisible = ref(false)

const loginForm = ref({
  account: '',
  password: ''
})

const resetForm = ref({
  email: ''
})

const loginRules = {
  account: [
    { required: true, message: '请输入用户名或邮箱', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 8, message: '密码长度至少8位', trigger: 'blur' }
  ]
}

const resetRules = {
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ]
}

const handleLogin = async () => {
  if (!loginFormRef.value) return

  await loginFormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        await userStore.login(loginForm.value)
        const redirect = route.query.redirect || '/'
        router.push(redirect)
      } catch (error) {
        console.error('登录失败:', error)
      } finally {
        loading.value = false
      }
    }
  })
}

const showResetDialog = () => {
  resetDialogVisible.value = true
}

const handleResetPassword = async () => {
  if (!resetFormRef.value) return

  await resetFormRef.value.validate(async (valid) => {
    if (valid) {
      resetLoading.value = true
      try {
        await userStore.resetPassword(resetForm.value)
        resetDialogVisible.value = false
      } catch (error) {
        console.error('重置密码失败:', error)
      } finally {
        resetLoading.value = false
      }
    }
  })
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, var(--primary-lightest) 0%, var(--white) 100%);
  padding: 20px;
  position: relative;
}

.back-btn {
  position: absolute;
  top: 20px;
  left: 20px;
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--primary-color);
  font-size: 16px;
  cursor: pointer;
  padding: 8px 12px;
  border-radius: var(--radius-medium);
  transition: all 0.3s ease;
}

.back-btn:hover {
  background-color: var(--primary-lightest);
}

.login-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  max-width: 900px;
  width: 100%;
  background: var(--white);
  border-radius: var(--radius-large);
  box-shadow: var(--shadow-dark);
  overflow: hidden;
}

.login-left {
  background: linear-gradient(135deg, var(--primary-color), var(--primary-light));
  padding: 60px 40px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  color: var(--white);
}

.brand {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 20px;
}

.brand h1 {
  font-size: 24px;
  font-weight: 700;
}

.slogan {
  font-size: 16px;
  opacity: 0.9;
  margin-bottom: 40px;
}

.features {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 15px;
}

.login-right {
  padding: 60px 40px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.login-form-container {
  width: 100%;
  max-width: 350px;
}

.login-form-container h2 {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 10px;
}

.login-tip {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 30px;
}

.login-form {
  margin-top: 20px;
}

.form-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
}

.login-btn {
  width: 100%;
  height: 44px;
  font-size: 16px;
}

.login-footer {
  text-align: center;
  margin-top: 25px;
  font-size: 14px;
  color: var(--text-secondary);
}

.register-link {
  color: var(--primary-color);
  font-weight: 500;
  margin-left: 5px;
}

@media (max-width: 768px) {
  .login-container {
    grid-template-columns: 1fr;
  }

  .login-left {
    display: none;
  }

  .login-right {
    padding: 40px 30px;
  }
}
</style>
