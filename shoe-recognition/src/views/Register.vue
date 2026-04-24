<template>
  <div class="register-page">
    <div class="back-btn" @click="router.push('/')">
      <el-icon :size="24"><ArrowLeft /></el-icon>
      <span>返回</span>
    </div>
    <div class="register-container">
      <div class="register-left">
        <div class="brand">
          <el-icon :size="40">
            <Goods />
          </el-icon>
          <h1>智能鞋类识别系统</h1>
        </div>
        <p class="slogan">加入我们，开启智能洗护之旅</p>
        <div class="features">
          <div class="feature-item">
            <el-icon>
              <Check />
            </el-icon>
            <span>免费注册使用</span>
          </div>
          <div class="feature-item">
            <el-icon>
              <Check />
            </el-icon>
            <span>海量洗涤方案</span>
          </div>
          <div class="feature-item">
            <el-icon>
              <Check />
            </el-icon>
            <span>AI智能识别</span>
          </div>
        </div>
      </div>

      <div class="register-right">
        <div class="register-form-container">
          <h2>注册</h2>
          <p class="register-tip">创建账号，享受更多服务</p>

          <el-form ref="registerFormRef" :model="registerForm" :rules="registerRules" class="register-form">
            <el-form-item prop="username">
              <el-input v-model="registerForm.username" placeholder="请输入用户名(4-50字符)" size="large" prefix-icon="User" />
            </el-form-item>

            <el-form-item prop="email">
              <el-input v-model="registerForm.email" placeholder="请输入邮箱" size="large" prefix-icon="Message" />
            </el-form-item>

            <el-form-item prop="nickname">
              <el-input v-model="registerForm.nickname" placeholder="请输入昵称(可选)" size="large" prefix-icon="UserFilled" />
            </el-form-item>

            <el-form-item prop="password">
              <el-input v-model="registerForm.password" type="password" placeholder="请输入密码(至少8位，含字母和数字)" size="large"
                prefix-icon="Lock" show-password />
            </el-form-item>

            <el-form-item prop="confirmPassword">
              <el-input v-model="registerForm.confirmPassword" type="password" placeholder="请确认密码" size="large"
                prefix-icon="Lock" show-password @keyup.enter="handleRegister" />
            </el-form-item>

            <el-form-item>
              <el-checkbox v-model="agreeTerms">
                我已阅读并同意 <a href="#" class="terms-link">服务条款</a>
                和 <a href="#" class="terms-link">隐私政策</a>
              </el-checkbox>
            </el-form-item>

            <el-form-item>
              <el-button type="primary" size="large" class="register-btn" :loading="loading" :disabled="!agreeTerms"
                @click="handleRegister">
                注册
              </el-button>
            </el-form-item>
          </el-form>

          <div class="register-footer">
            <span>已有账号？</span>
            <router-link to="/login" class="login-link">立即登录</router-link>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()

const registerFormRef = ref(null)
const loading = ref(false)
const agreeTerms = ref(false)

const registerForm = ref({
  username: '',
  email: '',
  nickname: '',
  password: '',
  confirmPassword: ''
})

const validatePassword = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请输入密码'))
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
    callback(new Error('请再次输入密码'))
  } else if (value !== registerForm.value.password) {
    callback(new Error('两次输入密码不一致'))
  } else {
    callback()
  }
}

const registerRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 4, max: 50, message: '用户名长度在4-50个字符', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  nickname: [
    { max: 50, message: '昵称最多50个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, validator: validatePassword, trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

const handleRegister = async () => {
  if (!agreeTerms.value) {
    ElMessage.warning('请阅读并同意服务条款和隐私政策')
    return
  }

  if (!registerFormRef.value) return

  await registerFormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        const { confirmPassword, ...submitData } = registerForm.value
        await userStore.register(submitData)
        router.push('/login')
      } catch (error) {
        console.error('注册失败:', error)
      } finally {
        loading.value = false
      }
    }
  })
}
</script>

<style scoped>
.register-page {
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

.register-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  max-width: 900px;
  width: 100%;
  background: var(--white);
  border-radius: var(--radius-large);
  box-shadow: var(--shadow-dark);
  overflow: hidden;
}

.register-left {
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

.register-right {
  padding: 60px 40px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.register-form-container {
  width: 100%;
  max-width: 350px;
}

.register-form-container h2 {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 10px;
}

.register-tip {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 30px;
}

.register-form {
  margin-top: 20px;
}

.terms-link {
  color: var(--primary-color);
}

.register-btn {
  width: 100%;
  height: 44px;
  font-size: 16px;
}

.register-footer {
  text-align: center;
  margin-top: 25px;
  font-size: 14px;
  color: var(--text-secondary);
}

.login-link {
  color: var(--primary-color);
  font-weight: 500;
  margin-left: 5px;
}

@media (max-width: 768px) {
  .register-container {
    grid-template-columns: 1fr;
  }

  .register-left {
    display: none;
  }

  .register-right {
    padding: 40px 30px;
  }
}
</style>
