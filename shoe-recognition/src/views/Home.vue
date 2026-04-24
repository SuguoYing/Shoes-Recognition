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
  background: var(--white);
}

.hero-section {
  padding: 80px 0;
  background: linear-gradient(135deg, var(--primary-lightest) 0%, var(--white) 100%);
}

.hero-section .container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 60px;
  align-items: center;
}

.hero-title {
  font-size: 48px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1.3;
  margin-bottom: 20px;
}

.hero-title .highlight {
  display: block;
  background: linear-gradient(135deg, var(--primary-color), var(--primary-light));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.hero-desc {
  font-size: 18px;
  color: var(--text-secondary);
  line-height: 1.8;
  margin-bottom: 30px;
}

.hero-actions {
  display: flex;
  gap: 16px;
}

.hero-actions a {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 14px 28px;
  border-radius: var(--radius-base);
  font-size: 16px;
  font-weight: 500;
  transition: var(--transition-base);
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
  width: 300px;
  height: 300px;
  background: linear-gradient(135deg, var(--primary-lightest), var(--white));
  border-radius: var(--radius-large);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: var(--shadow-base);
  color: var(--primary-color);
}

.features-section {
  padding: 80px 0;
  background: var(--white);
}

.section-title {
  text-align: center;
  font-size: 36px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 50px;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 30px;
}

.feature-card {
  background: var(--white);
  padding: 40px 30px;
  border-radius: var(--radius-base);
  text-align: center;
  transition: var(--transition-base);
  border: 1px solid var(--border-color-light);
}

.feature-card:hover {
  transform: translateY(-8px);
  box-shadow: var(--shadow-base);
  border-color: var(--primary-lighter);
}

.feature-icon {
  width: 80px;
  height: 80px;
  margin: 0 auto 20px;
  background: var(--primary-lightest);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--primary-color);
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
  line-height: 1.6;
}

.how-it-works {
  padding: 80px 0;
  background: var(--background-light);
}

.steps-container {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 50px;
}

.step-item {
  flex: 1;
  text-align: center;
}

.step-number {
  width: 60px;
  height: 60px;
  margin: 0 auto 20px;
  background: linear-gradient(135deg, var(--primary-color), var(--primary-light));
  color: var(--white);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  font-weight: 700;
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
  color: var(--primary-light);
  margin: 0 20px;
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
