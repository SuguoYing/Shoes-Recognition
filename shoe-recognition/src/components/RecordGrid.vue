<template>
  <div v-loading="loading" class="records-grid">
    <div 
      v-for="record in records" 
      :key="record.task_id" 
      class="record-card"
      @click="$emit('click', record.task_id)"
    >
      <div class="record-image">
        <img :src="record.thumbnail_url" :alt="record.primary_shoe?.shoe_type" />
        <div class="image-overlay">
          <el-icon :size="24"><View /></el-icon>
        </div>
      </div>
      <div class="record-info">
        <div class="record-header">
          <h4>{{ record.primary_shoe?.shoe_type || '未识别' }}</h4>
          <el-tag 
            :type="record.is_public ? 'success' : 'info'" 
            size="small"
            effect="plain"
          >
            {{ record.is_public ? '公开' : '私人' }}
          </el-tag>
        </div>
        <p v-if="record.primary_shoe?.brand">品牌: {{ record.primary_shoe.brand }}</p>
        <p v-if="record.primary_shoe?.confidence" class="confidence">
          置信度: {{ (record.primary_shoe.confidence * 100).toFixed(0) }}%
        </p>
        <p class="record-time">{{ formatTime(record.created_at) }}</p>
      </div>
      <div class="record-actions">
        <el-button 
          text 
          :type="isFavorited(record.primary_shoe?.instance_id) ? 'warning' : 'primary'" 
          size="small" 
          @click.stop="$emit('toggle-favorite', record)"
        >
          <el-icon>
            <component :is="isFavorited(record.primary_shoe?.instance_id) ? 'StarFilled' : 'Star'" />
          </el-icon>
          {{ isFavorited(record.primary_shoe?.instance_id) ? '已收藏' : '收藏' }}
        </el-button>
        <el-button 
          text 
          :type="record.is_public ? 'warning' : 'success'" 
          size="small" 
          @click.stop="$emit('toggle-visibility', record)"
        >
          <el-icon>
            <component :is="record.is_public ? 'Hide' : 'View'" />
          </el-icon>
          {{ record.is_public ? '设为私人' : '设为公开' }}
        </el-button>
      </div>
      <div class="record-status">
        <el-tag :type="getStatusType(record.status)" size="small">
          {{ getStatusText(record.status) }}
        </el-tag>
      </div>
    </div>

    <div v-if="!records.length && !loading" class="empty-state">
      <el-icon :size="60">
        <Clock />
      </el-icon>
      <p>{{ emptyText }}</p>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { getStatusText, getStatusType } from '@/constants/options'
import dayjs from 'dayjs'

const props = defineProps({
  records: {
    type: Array,
    default: () => []
  },
  loading: {
    type: Boolean,
    default: false
  },
  favorites: {
    type: Array,
    default: () => []
  },
  emptyText: {
    type: String,
    default: '暂无检测记录'
  }
})

defineEmits(['click', 'toggle-favorite', 'toggle-visibility'])

const formatTime = (time) => {
  return time ? dayjs(time).format('YYYY-MM-DD HH:mm') : ''
}

const isFavorited = (instanceId) => {
  if (!instanceId) return false
  return props.favorites.some(f => f.instance_id === instanceId)
}
</script>

<style scoped>
.records-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
  min-height: 200px;
}

.record-card {
  background: var(--glass-bg);
  backdrop-filter: var(--blur-glass);
  -webkit-backdrop-filter: var(--blur-glass);
  border-radius: var(--radius-large);
  overflow: hidden;
  transition: var(--transition-smooth);
  cursor: pointer;
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-card);
  position: relative;
}

.record-card:hover {
  transform: translateY(-6px);
  box-shadow: var(--shadow-card-hover);
  border-color: var(--primary-lighter);
}

.record-image {
  width: 100%;
  height: 180px;
  overflow: hidden;
  background: var(--background-light);
  position: relative;
}

.record-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.5s cubic-bezier(0.4, 0, 0.2, 1);
}

.record-card:hover .record-image img {
  transform: scale(1.08);
}

.image-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: linear-gradient(180deg, rgba(74, 144, 226, 0.1) 0%, rgba(74, 144, 226, 0.5) 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.3s ease;
  color: white;
}

.record-card:hover .image-overlay {
  opacity: 1;
}

.record-info {
  padding: 16px;
}

.record-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.record-info h4 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.record-info p {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 6px 0;
}

.confidence {
  color: var(--text-placeholder);
}

.record-time {
  font-size: 12px !important;
  color: var(--text-placeholder) !important;
  margin-top: 8px !important;
}

.record-actions {
  padding: 12px 16px;
  background: var(--primary-gradient-soft);
  display: flex;
  justify-content: space-between;
  gap: 8px;
  border-top: 1px solid var(--border-color-light);
}

.record-status {
  position: absolute;
  top: 10px;
  right: 10px;
  z-index: 2;
}

.empty-state {
  grid-column: 1 / -1;
  text-align: center;
  padding: 60px 20px;
  color: var(--text-placeholder);
}

.empty-state p {
  margin-top: 15px;
  font-size: 16px;
}

@media (max-width: 768px) {
  .records-grid {
    grid-template-columns: 1fr;
  }
}
</style>
