<template>
  <div class="settings-page">
    <div class="page-header">
      <h2>系统设置</h2>
      <p class="page-desc">系统配置信息（只读）</p>
    </div>

    <el-descriptions :column="2" border class="settings-descriptions">
      <el-descriptions-item label="站点名称">{{ settingsForm.siteName }}</el-descriptions-item>
      <el-descriptions-item label="默认LLM模型">{{ settingsForm.defaultLLMModel }}</el-descriptions-item>
      <el-descriptions-item label="最大上传大小">{{ settingsForm.maxUploadSize }} MB</el-descriptions-item>
      <el-descriptions-item label="允许游客检测">
        <el-tag :type="settingsForm.allowGuestDetection ? 'success' : 'danger'">
          {{ settingsForm.allowGuestDetection ? '是' : '否' }}
        </el-tag>
      </el-descriptions-item>
      <el-descriptions-item label="允许注册">
        <el-tag :type="settingsForm.enableRegistration ? 'success' : 'danger'">
          {{ settingsForm.enableRegistration ? '是' : '否' }}
        </el-tag>
      </el-descriptions-item>
      <el-descriptions-item label="启用检测功能">
        <el-tag :type="settingsForm.enableDetection ? 'success' : 'danger'">
          {{ settingsForm.enableDetection ? '是' : '否' }}
        </el-tag>
      </el-descriptions-item>
      <el-descriptions-item label="启用建议功能">
        <el-tag :type="settingsForm.enableSuggestions ? 'success' : 'danger'">
          {{ settingsForm.enableSuggestions ? '是' : '否' }}
        </el-tag>
      </el-descriptions-item>
      <el-descriptions-item label="系统描述" :span="2">
        {{ settingsForm.systemDescription }}
      </el-descriptions-item>
    </el-descriptions>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { adminApi } from '@/api/admin'

const settingsForm = ref({
  siteName: '',
  systemDescription: '',
  enableRegistration: true,
  enableDetection: true,
  enableSuggestions: true,
  defaultLLMModel: '',
  maxUploadSize: 10,
  allowGuestDetection: true
})

onMounted(async () => {
  await loadSettings()
})

const loadSettings = async () => {
  try {
    const res = await adminApi.getConfig()
    settingsForm.value = res.data
  } catch (error) {
    console.error('加载配置失败:', error)
    ElMessage.error('加载配置失败')
  }
}
</script>

<style scoped>
.settings-page {
  background: var(--white);
  padding: 25px;
  border-radius: var(--radius-base);
  box-shadow: var(--shadow-light);
}

.page-header {
  margin-bottom: 25px;
}

.page-header h2 {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.page-desc {
  color: var(--text-secondary);
  font-size: 14px;
}

.settings-descriptions {
  margin-top: 20px;
}
</style>
