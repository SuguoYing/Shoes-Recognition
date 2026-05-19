<template>
  <div class="home-page">
    <section class="hero-section">
      <div class="container">
        <div class="hero-content">
          <h1 class="hero-title">
            智能鞋类识别
            <span class="highlight">让洗护更简单</span>
          </h1>
          <p class="hero-desc">
            基于YOLO深度学习模型，自动识别鞋类类型、材质及脏污程度，提供专业洗涤护理建议
          </p>
          <div class="hero-actions">
            <router-link to="/upload" class="btn-primary">
              <el-icon><Upload /></el-icon>
              立即识别
            </router-link>
          </div>
        </div>
        <div class="hero-image">
          <div class="shoe-showcase">
            <div class="shoe-card">
              <el-icon :size="80"><Goods /></el-icon>
            </div>
          </div>
        </div>
      </div>
    </section>
    
    <section class="features-section">
      <div class="container">
        <h2 class="section-title">核心功能</h2>
        <div class="features-grid">
          <div class="feature-card">
            <div class="feature-icon">
              <el-icon :size="40"><Camera /></el-icon>
            </div>
            <h3>智能识别</h3>
            <p>上传鞋子照片，AI自动识别类型、品牌、材质等信息</p>
          </div>
          
          <div class="feature-card">
            <div class="feature-icon">
              <el-icon :size="40"><DataAnalysis /></el-icon>
            </div>
            <h3>脏污评估</h3>
            <p>智能检测脏污程度和区域，精准定位清洁重点</p>
          </div>
          
          <div class="feature-card">
            <div class="feature-icon">
              <el-icon :size="40"><Document /></el-icon>
            </div>
            <h3>洗涤建议</h3>
            <p>根据识别结果提供专业洗护方案和步骤教程</p>
          </div>
          
          <div class="feature-card">
            <div class="feature-icon">
              <el-icon :size="40"><User /></el-icon>
            </div>
            <h3>个人中心</h3>
            <p>管理您的鞋柜、清洗日程，记录洗护历史</p>
          </div>
        </div>
      </div>
    </section>
    
    <section class="how-it-works">
      <div class="container">
        <h2 class="section-title">使用流程</h2>
        <div class="steps-container">
          <div class="step-item">
            <div class="step-number">01</div>
            <h3>上传照片</h3>
            <p>拍摄或选择鞋子照片上传</p>
          </div>
          <div class="step-arrow">
            <el-icon :size="30"><ArrowRight /></el-icon>
          </div>
          <div class="step-item">
            <div class="step-number">02</div>
            <h3>AI识别</h3>
            <p>系统自动分析鞋子信息</p>
          </div>
          <div class="step-arrow">
            <el-icon :size="30"><ArrowRight /></el-icon>
          </div>
          <div class="step-item">
            <div class="step-number">03</div>
            <h3>查看结果</h3>
            <p>获取详细识别报告</p>
          </div>
          <div class="step-arrow">
            <el-icon :size="30"><ArrowRight /></el-icon>
          </div>
          <div class="step-item">
            <div class="step-number">04</div>
            <h3>洗涤建议</h3>
            <p>获得专业洗护方案</p>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
</script>

<style scoped>
.home-page {
  overflow: hidden;
}

.hero-section {
  padding: 100px 0;
  background: linear-gradient(135deg, #e8f3fc 0%, #f0f7ff 30%, #fafcff 60%, #f5f0ff 100%);
  position: relative;
}

.hero-section::before {
  content: '';
  position: absolute;
  inset: 0;
  background: 
    radial-gradient(ellipse at 20% 50%, rgba(74, 144, 226, 0.08) 0%, transparent 50%),
    radial-gradient(ellipse at 80% 20%, rgba(127, 172, 240, 0.06) 0%, transparent 50%),
    radial-gradient(ellipse at 60% 80%, rgba(184, 212, 247, 0.05) 0%, transparent 50%);
  pointer-events: none;
}

.hero-section .container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 60px;
  align-items: center;
  position: relative;
  z-index: 1;
}

.hero-title {
  font-size: 52px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1.3;
  margin-bottom: 20px;
  letter-spacing: -0.5px;
}

.hero-title .highlight {
  display: block;
  background: linear-gradient(135deg, var(--primary-color), var(--primary-light), #667eea);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  background-size: 200% 200%;
  animation: gradient-shift 4s ease infinite;
}

@keyframes gradient-shift {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

.hero-desc {
  font-size: 18px;
  color: var(--text-secondary);
  line-height: 1.8;
  margin-bottom: 36px;
}

.hero-actions {
  display: flex;
  gap: 16px;
}

.hero-actions a {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 16px 36px;
  border-radius: var(--radius-large);
  font-size: 16px;
  font-weight: 500;
  transition: var(--transition-base);
  background: var(--primary-gradient);
  color: var(--white);
  box-shadow: 0 6px 20px rgba(74, 144, 226, 0.35);
  letter-spacing: 0.5px;
}

.hero-actions a:hover {
  background: var(--primary-gradient-hover);
  transform: translateY(-3px);
  box-shadow: 0 10px 30px rgba(74, 144, 226, 0.45);
}

.hero-actions a:active {
  transform: translateY(0);
}

.hero-image {
  display: flex;
  justify-content: center;
  align-items: center;
}

.shoe-showcase {
  position: relative;
}

.shoe-card {
  width: 320px;
  height: 320px;
  background: var(--glass-bg);
  backdrop-filter: var(--blur-glass);
  -webkit-backdrop-filter: var(--blur-glass);
  border-radius: var(--radius-xl);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: var(--shadow-card);
  color: var(--primary-color);
  border: 1px solid var(--glass-border);
  animation: float 4s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-12px); }
}

.features-section {
  padding: 100px 0;
  background: var(--white);
  position: relative;
}

.section-title {
  text-align: center;
  font-size: 40px;
  font-weight: 700;
  background: linear-gradient(135deg, var(--primary-dark), var(--primary-color));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 60px;
  letter-spacing: 1px;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 24px;
}

.feature-card {
  background: var(--glass-bg);
  backdrop-filter: var(--blur-glass);
  -webkit-backdrop-filter: var(--blur-glass);
  padding: 40px 28px;
  border-radius: var(--radius-xl);
  text-align: center;
  transition: var(--transition-smooth);
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-card);
}

.feature-card:hover {
  transform: translateY(-8px);
  box-shadow: var(--shadow-card-hover);
  border-color: var(--primary-lighter);
}

.feature-icon {
  width: 80px;
  height: 80px;
  margin: 0 auto 24px;
  background: var(--primary-gradient);
  border-radius: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--white);
  box-shadow: 0 8px 20px rgba(74, 144, 226, 0.25);
  transition: var(--transition-base);
}

.feature-card:hover .feature-icon {
  transform: scale(1.1) translateY(-4px);
  box-shadow: 0 12px 28px rgba(74, 144, 226, 0.35);
}

.feature-card h3 {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 12px;
}

.feature-card p {
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.7;
}

.how-it-works {
  padding: 100px 0;
  background: linear-gradient(180deg, var(--background-light) 0%, var(--white) 100%);
  position: relative;
}

.steps-container {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 60px;
}

.step-item {
  flex: 1;
  text-align: center;
}

.step-number {
  width: 72px;
  height: 72px;
  margin: 0 auto 24px;
  background: var(--primary-gradient);
  color: var(--white);
  border-radius: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  font-weight: 700;
  box-shadow: 0 8px 20px rgba(74, 144, 226, 0.3);
  transition: var(--transition-base);
}

.step-item:hover .step-number {
  transform: scale(1.1) translateY(-4px);
  box-shadow: 0 12px 28px rgba(74, 144, 226, 0.4);
}

.step-item h3 {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 10px;
}

.step-item p {
  font-size: 14px;
  color: var(--text-secondary);
}

.step-arrow {
  color: var(--primary-lighter);
  margin: 0 20px;
  transition: var(--transition-base);
}

.step-item:hover + .step-arrow,
.step-arrow:hover {
  color: var(--primary-color);
  transform: translateX(4px);
}

@media (max-width: 1024px) {
  .hero-section .container {
    grid-template-columns: 1fr;
    text-align: center;
  }
  
  .hero-actions {
    justify-content: center;
  }
  
  .features-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .hero-title {
    font-size: 36px;
  }
  
  .features-grid {
    grid-template-columns: 1fr;
  }
  
  .steps-container {
    flex-direction: column;
    gap: 30px;
  }
  
  .step-arrow {
    transform: rotate(90deg);
  }
}
</style>
