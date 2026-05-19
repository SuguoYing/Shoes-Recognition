export const MATERIAL_OPTIONS = [
  { label: '真皮', value: '真皮' },
  { label: '帆布', value: '帆布' },
  { label: '网面', value: '网面' },
  { label: '合成革', value: '合成革' },
  { label: '绒面/麂皮', value: '绒面' },
  { label: '橡胶', value: '橡胶' },
  { label: '织物', value: '织物' },
  { label: '人造革', value: '人造革' },
  { label: '尼龙', value: '尼龙' },
  { label: '棉质', value: '棉质' }
]

export const DIRT_LEVEL_OPTIONS = [
  { label: '干净', value: 'clean', color: 'success' },
  { label: '轻微脏污', value: 'light', color: 'info' },
  { label: '中度脏污', value: 'medium', color: 'warning' },
  { label: '重度脏污', value: 'heavy', color: 'warning' },
  { label: '严重脏污', value: 'severe', color: 'danger' }
]

export const STAGE_TEXT_MAP = {
  'upload': '上传图片',
  'yolo_detection': '目标检测',
  'parallel_inference': '属性分析',
  'llm_generation': '生成洗涤方案',
  'completed': '处理完成'
}

export const STATUS_TEXT_MAP = {
  'pending': '等待中',
  'processing': '处理中',
  'completed': '已完成',
  'failed': '失败'
}

export const STATUS_TYPE_MAP = {
  'pending': 'info',
  'processing': 'warning',
  'completed': 'success',
  'failed': 'danger'
}

export const DEFAULT_SUPPLEMENT_FORM = {
  manual_material: '',
  manual_dirt_level: '',
  manual_dirt_desc: '',
  user_notes: '',
  detect_brand: true,
  priority: false
}

export const getDirtLevelText = (level) => {
  const option = DIRT_LEVEL_OPTIONS.find(opt => opt.value === level)
  return option ? option.label : level || '未评估'
}

export const getDirtLevelColor = (level) => {
  const option = DIRT_LEVEL_OPTIONS.find(opt => opt.value === level)
  return option ? option.color : 'info'
}

export const getStageText = (stage) => {
  return STAGE_TEXT_MAP[stage] || stage
}

export const getStatusText = (status) => {
  return STATUS_TEXT_MAP[status] || '未知'
}

export const getStatusType = (status) => {
  return STATUS_TYPE_MAP[status] || 'info'
}
