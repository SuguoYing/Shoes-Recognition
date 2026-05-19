import request from '@/utils/request'

export const adminApi = {
  // 统计相关
  getStatistics() {
    return request({
      url: '/admin/statistics',
      method: 'get',
    })
  },

  getTrends(params) {
    return request({
      url: '/admin/statistics/trends',
      method: 'get',
      params,
    })
  },

  // 模型管理
  getModels() {
    return request({
      url: '/admin/models',
      method: 'get',
    })
  },

  uploadModel(data) {
    return request({
      url: '/admin/models',
      method: 'post',
      data,
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
  },

  setDefaultModel(modelId) {
    return request({
      url: `/admin/models/${modelId}/default`,
      method: 'put',
    })
  },

  deleteModel(modelId) {
    return request({
      url: `/admin/models/${modelId}`,
      method: 'delete',
    })
  },

  getModelAccuracy(modelType, params) {
    return request({
      url: `/admin/models/${modelType}/accuracy`,
      method: 'get',
      params,
    })
  },

  // 识别任务管理
  getTasks(params) {
    return request({
      url: '/admin/tasks',
      method: 'get',
      params,
    })
  },

  getTaskDetail(taskId) {
    return request({
      url: `/admin/tasks/${taskId}`,
      method: 'get',
    })
  },

  getLLMInput(taskId) {
    return request({
      url: `/admin/tasks/${taskId}/llm-input`,
      method: 'get',
    })
  },

  retryTask(taskId) {
    return request({
      url: `/admin/tasks/${taskId}/retry`,
      method: 'post',
    })
  },

  cancelTask(taskId) {
    return request({
      url: `/admin/tasks/${taskId}/cancel`,
      method: 'post',
    })
  },

  deleteTask(taskId) {
    return request({
      url: `/admin/tasks/${taskId}`,
      method: 'delete',
    })
  },

  // 建议内容管理
  getSuggestions(params) {
    return request({
      url: '/admin/suggestions',
      method: 'get',
      params,
    })
  },

  getSuggestionDetail(suggestionId) {
    return request({
      url: `/admin/suggestions/${suggestionId}`,
      method: 'get',
    })
  },

  updateSuggestion(suggestionId, data) {
    return request({
      url: `/admin/suggestions/${suggestionId}`,
      method: 'put',
      data,
    })
  },

  deleteSuggestion(suggestionId) {
    return request({
      url: `/admin/suggestions/${suggestionId}`,
      method: 'delete',
    })
  },

  getLLMModels() {
    return request({
      url: '/admin/suggestions/models/list',
      method: 'get',
    })
  },

  // 用户管理
  getUsers(params) {
    return request({
      url: '/admin/users',
      method: 'get',
      params,
    })
  },

  getUserDetail(userId) {
    return request({
      url: `/admin/users/${userId}`,
      method: 'get',
    })
  },

  updateUserStatus(userId, data) {
    return request({
      url: `/admin/users/${userId}/status`,
      method: 'put',
      data,
    })
  },

  updateUserRole(userId, data) {
    return request({
      url: `/admin/users/${userId}/role`,
      method: 'put',
      data,
    })
  },

  getUserDetectionHistory(userId, params) {
    return request({
      url: `/admin/users/${userId}/history`,
      method: 'get',
      params,
    })
  },

  // 系统设置（只读）
  getConfig() {
    return request({
      url: '/admin/config',
      method: 'get',
    })
  },

  getModelRuntimeConfig() {
    return request({
      url: '/admin/config/model-runtime',
      method: 'get',
    })
  },
}
