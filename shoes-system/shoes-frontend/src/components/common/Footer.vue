<template>
  <footer class="footer">
    <div class="container">
      <div class="footer-content">
        <div class="footer-section">
          <h3 class="footer-title">关于我们</h3>
          <p class="footer-desc">
            智能鞋类识别系统，基于YOLO深度学习模型，为您提供专业的鞋类识别与洗护建议服务。
          </p>
        </div>
        
        <div class="footer-section">
          <h3 class="footer-title">快速链接</h3>
          <div class="footer-links">
            <router-link to="/">首页</router-link>
            <router-link to="/upload">图像识别</router-link>
          </div>
        </div>
        
        <div class="footer-section">
          <h3 class="footer-title">联系我们</h3>
          <div class="footer-contact">
            <p><el-icon><Message /></el-icon> 2723780974@qq.com</p>
            <p><el-icon><Phone /></el-icon> 13834542639</p>
          </div>
        </div>
      </div>
      
      <div class="footer-bottom">
        <p>&copy; 2026 智能鞋类识别系统. All rights reserved.</p>
      </div>
    </div>
  </footer>
</template>

<script setup>
</script>

<style scoped>
.footer {
  background: var(--white);
  border-top: 1px solid var(--border-color);
  margin-top: 60px;
}

.footer-content {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 40px;
  padding: 40px 0;
}

.footer-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 16px;
}

.footer-desc {
  color: var(--text-secondary);
  line-height: 1.8;
  font-size: 14px;
}

.footer-links {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.footer-links a {
  color: var(--text-secondary);
  font-size: 14px;
  transition: var(--transition-base);
}

.footer-links a:hover {
  color: var(--primary-color);
}

.footer-contact p {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--text-secondary);
  font-size: 14px;
  margin-bottom: 12px;
}

.footer-bottom {
  border-top: 1px solid var(--border-color-light);
  padding: 20px 0;
  text-align: center;
}

.footer-bottom p {
  color: var(--text-placeholder);
  font-size: 13px;
}

@media (max-width: 768px) {
  .footer-content {
    grid-template-columns: 1fr;
    gap: 30px;
  }
}
</style>
