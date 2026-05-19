<template>
  <div class="dashboard-page">
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon" style="background: var(--primary-lightest)">
          <el-icon :size="24" style="color: var(--primary-color)">
            <Camera />
          </el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ statistics.detections?.today || 0 }}</div>
          <div class="stat-label">今日检测</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon" style="background: #e8f5e9">
          <el-icon :size="24" style="color: #52c41a">
            <User />
          </el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ statistics.users?.total || 0 }}</div>
          <div class="stat-label">总用户数</div>
        </div>
        <div class="stat-extra">
          <span class="extra-label">今日新增</span>
          <span class="extra-value">+{{ statistics.users?.new_today || 0 }}</span>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon" style="background: #fff3e0">
          <el-icon :size="24" style="color: #fa8c16">
            <Aim />
          </el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ formatPercent(statistics.detections?.success_rate) }}</div>
          <div class="stat-label">检测成功率</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon" style="background: #f3e5f5">
          <el-icon :size="24" style="color: #9c27b0">
            <Timer />
          </el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ formatMs(statistics.performance?.avg_processing_ms) }}</div>
          <div class="stat-label">平均处理时间</div>
        </div>
      </div>
    </div>

    <div class="charts-row">
      <div class="chart-card">
        <div class="chart-header">
          <h3>检测趋势</h3>
          <el-radio-group v-model="trendType" size="small" @change="loadTrends">
            <el-radio-button value="day">今日</el-radio-button>
            <el-radio-button value="week">本周</el-radio-button>
            <el-radio-button value="month">本月</el-radio-button>
          </el-radio-group>
        </div>
        <div ref="trendChartRef" class="chart-container"></div>
      </div>

      <div class="chart-card">
        <h3>系统性能</h3>
        <div class="performance-stats">
          <div class="perf-item">
            <span class="perf-label">总检测次数</span>
            <span class="perf-value">{{ statistics.detections?.total || 0 }}</span>
          </div>
          <div class="perf-item">
            <span class="perf-label">今日活跃用户</span>
            <span class="perf-value">{{ statistics.users?.active_today || 0 }}</span>
          </div>
          <div class="perf-item">
            <span class="perf-label">平均LLM耗时</span>
            <span class="perf-value">{{ formatMs(statistics.performance?.avg_llm_ms) }}</span>
          </div>
          <div class="perf-item">
            <span class="perf-label">成功率</span>
            <span class="perf-value">{{ formatPercent(statistics.detections?.success_rate) }}</span>
          </div>
        </div>
      </div>
    </div>

    <div class="bottom-row">
      <div class="models-card">
        <div class="card-header">
          <h3>模型状态</h3>
          <el-button text type="primary" @click="goToModels">查看全部</el-button>
        </div>
        <el-table :data="models" style="width: 100%">
          <el-table-column prop="name" label="模型名称" />
          <el-table-column prop="model_type" label="类型">
            <template #default="{ row }">
              <el-tag size="small">{{ getModelTypeText(row.model_type) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="version" label="版本" />
          <el-table-column prop="accuracy" label="准确率">
            <template #default="{ row }">
              {{ row.accuracy ? (row.accuracy * 100).toFixed(1) + '%' : '-' }}
            </template>
          </el-table-column>
          <el-table-column prop="is_default" label="默认">
            <template #default="{ row }">
              <el-tag v-if="row.is_default" type="success" size="small">默认</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="total_inferences" label="推理次数">
            <template #default="{ row }">
              {{ row.total_inferences?.toLocaleString() || 0 }}
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { adminApi } from '@/api/admin'

const router = useRouter()
const trendChartRef = ref(null)
const trendType = ref('day')

const statistics = ref({
  users: { total: 0, active_today: 0, new_today: 0 },
  detections: { total: 0, today: 0, success_rate: 0 },
  performance: { avg_processing_ms: 0, avg_llm_ms: 0 }
})

const models = ref([])
const trendData = ref([])
let trendChart = null

onMounted(async () => {
  await Promise.all([
    loadStatistics(),
    loadTrends(),
    loadModels()
  ])
  initTrendChart()
})

onUnmounted(() => {
  if (trendChart) {
    trendChart.dispose()
  }
  window.removeEventListener('resize', handleResize)
})

const handleResize = () => {
  trendChart?.resize()
}

const loadStatistics = async () => {
  try {
    const res = await adminApi.getStatistics()
    statistics.value = res.data
  } catch (error) {
    console.error('获取统计数据失败:', error)
  }
}

const loadTrends = async () => {
  try {
    const res = await adminApi.getTrends({ type: trendType.value })
    // 后端返回 { data_points: [...] } 结构
    trendData.value = res.data?.data_points || []
    if (trendChart) {
      updateTrendChart()
    }
  } catch (error) {
    console.error('获取趋势数据失败:', error)
  }
}

const loadModels = async () => {
  try {
    const res = await adminApi.getModels()
    models.value = (res.data || []).slice(0, 5)
  } catch (error) {
    console.error('获取模型列表失败:', error)
  }
}

const initTrendChart = () => {
  trendChart = echarts.init(trendChartRef.value)
  updateTrendChart()
  window.addEventListener('resize', handleResize)
}

const updateTrendChart = () => {
  const dates = trendData.value.map(item => item.date)
  const detections = trendData.value.map(item => item.detections)
  const users = trendData.value.map(item => item.users)

  const option = {
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: ['检测次数', '活跃用户数']
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: dates.length > 0 ? dates : ['暂无数据'],
      axisLabel: {
        rotate: dates.length > 10 ? 45 : 0
      }
    },
    yAxis: {
      type: 'value'
    },
    series: [
      {
        name: '检测次数',
        type: 'line',
        smooth: true,
        data: detections.length > 0 ? detections : [0],
        itemStyle: {
          color: '#4A90E2'
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(74, 144, 226, 0.3)' },
            { offset: 1, color: 'rgba(74, 144, 226, 0.05)' }
          ])
        }
      },
      {
        name: '活跃用户数',
        type: 'line',
        smooth: true,
        data: users.length > 0 ? users : [0],
        itemStyle: {
          color: '#67C23A'
        }
      }
    ]
  }

  trendChart.setOption(option, true)
}

const formatPercent = (value) => {
  if (!value) return '0%'
  return (value * 100).toFixed(1) + '%'
}

const formatMs = (ms) => {
  if (!ms) return '0ms'
  if (ms < 1000) return ms + 'ms'
  return (ms / 1000).toFixed(1) + 's'
}

const getModelTypeText = (type) => {
  const typeMap = {
    'yolo': 'YOLO检测',
    'classifier': '分类器',
    'brand': '品牌识别',
    'material': '材质识别',
    'color': '颜色识别',
    'llm': '大模型'
  }
  return typeMap[type] || type
}

const goToModels = () => {
  router.push('/admin/models')
}
</script>

<style scoped>
.dashboard-page {
  display: flex;
  flex-direction: column;
  gap: 30px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.stat-card {
  background: var(--glass-bg);
  backdrop-filter: var(--blur-glass);
  -webkit-backdrop-filter: var(--blur-glass);
  padding: 28px;
  border-radius: var(--radius-xl);
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-card);
  display: flex;
  align-items: center;
  gap: 18px;
  transition: var(--transition-smooth);
  position: relative;
  overflow: hidden;
}

.stat-card::after {
  content: '';
  position: absolute;
  top: -50%;
  right: -50%;
  width: 100%;
  height: 100%;
  background: radial-gradient(circle, rgba(74, 144, 226, 0.03) 0%, transparent 70%);
  pointer-events: none;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-card-hover);
  border-color: rgba(74, 144, 226, 0.15);
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: var(--radius-large);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: var(--transition-base);
}

.stat-card:hover .stat-icon {
  transform: scale(1.08);
}

.stat-info {
  flex: 1;
  position: relative;
  z-index: 1;
}

.stat-value {
  font-size: 30px;
  font-weight: 700;
  background: linear-gradient(135deg, var(--text-primary), var(--text-regular));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  line-height: 1.1;
  margin-bottom: 8px;
}

.stat-label {
  font-size: 13px;
  color: var(--text-secondary);
  font-weight: 500;
  letter-spacing: 0.3px;
}

.stat-extra {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  position: relative;
  z-index: 1;
}

.extra-label {
  font-size: 11px;
  color: var(--text-placeholder);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.extra-value {
  font-size: 18px;
  font-weight: 700;
  color: var(--success-color);
}

.charts-row {
  display: grid;
  grid-template-columns: 1.5fr 1fr;
  gap: 20px;
}

.chart-card {
  background: var(--glass-bg);
  backdrop-filter: var(--blur-glass);
  -webkit-backdrop-filter: var(--blur-glass);
  padding: 28px;
  border-radius: var(--radius-xl);
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-card);
  transition: var(--transition-smooth);
}

.chart-card:hover {
  box-shadow: var(--shadow-card-hover);
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.chart-card h3 {
  font-size: 16px;
  font-weight: 600;
  background: linear-gradient(135deg, var(--primary-dark), var(--primary-color));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin: 0;
}

.chart-container {
  height: 300px;
}

.performance-stats {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-top: 20px;
}

.perf-item {
  background: var(--primary-gradient-soft);
  padding: 22px;
  border-radius: var(--radius-large);
  border: 1px solid var(--border-color-light);
  transition: var(--transition-base);
}

.perf-item:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-light);
}

.perf-label {
  display: block;
  font-size: 12px;
  color: var(--text-secondary);
  margin-bottom: 10px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  font-weight: 500;
}

.perf-value {
  display: block;
  font-size: 26px;
  font-weight: 700;
  background: linear-gradient(135deg, var(--primary-dark), var(--primary-color));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.bottom-row {
  display: grid;
  grid-template-columns: 1fr;
  gap: 20px;
}

.models-card {
  background: var(--glass-bg);
  backdrop-filter: var(--blur-glass);
  -webkit-backdrop-filter: var(--blur-glass);
  padding: 28px;
  border-radius: var(--radius-xl);
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-card);
  transition: var(--transition-smooth);
}

.models-card:hover {
  box-shadow: var(--shadow-card-hover);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.card-header h3 {
  font-size: 16px;
  font-weight: 600;
  background: linear-gradient(135deg, var(--primary-dark), var(--primary-color));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin: 0;
}

@media (max-width: 1400px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .charts-row {
    grid-template-columns: 1fr;
  }
}
</style>
