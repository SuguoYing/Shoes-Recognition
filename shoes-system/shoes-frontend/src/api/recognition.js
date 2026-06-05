import request from '@/utils/request'

export const detectionApi = {
  submitTask(data) {
    const formData = new FormData()
    formData.append('image', data.image)
    if (data.manual_material) {
      formData.append('manual_material', data.manual_material)
    }
    if (data.manual_dirt_level) {
      formData.append('manual_dirt_level', data.manual_dirt_level)
    }
    if (data.manual_dirt_desc) {
      formData.append('manual_dirt_desc', data.manual_dirt_desc)
    }
    if (data.user_notes) {
      formData.append('user_notes', data.user_notes)
    }
    if (data.detect_brand !== undefined) {
      formData.append('detect_brand', data.detect_brand)
    }
    if (data.priority !== undefined) {
      formData.append('priority', data.priority)
    }

    return request({
      url: '/detection/tasks',
      method: 'post',
      data: formData,
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  getTaskStatus(taskId) {
    return request({
      url: `/detection/tasks/${taskId}/status`,
      method: 'get'
    })
  },

  getTaskResults(taskId, includeRaw = false) {
    return request({
      url: `/detection/tasks/${taskId}/results`,
      method: 'get',
      params: { include_raw: includeRaw }
    })
  },

  cancelTask(taskId) {
    return request({
      url: `/detection/tasks/${taskId}`,
      method: 'delete'
    })
  },

  submitFeedback(taskId, data) {
    return request({
      url: `/detection/tasks/${taskId}/feedback`,
      method: 'post',
      data
    })
  },

  submitCorrection(instanceId, data) {
    return request({
      url: `/detection/instances/${instanceId}/corrections`,
      method: 'post',
      data
    })
  },

  getModelDetails(instanceId) {
    return request({
      url: `/detection/instances/${instanceId}/model-details`,
      method: 'get'
    })
  }
}

export const historyApi = {
  getHistory(params) {
    return request({
      url: '/users/history',
      method: 'get',
      params
    })
  }
}

export const recognitionApi = {
  uploadImage(file) {
    const formData = new FormData()
    formData.append('image', file)
    return request({
      url: '/detection/tasks',
      method: 'post',
      data: formData,
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  getResult(taskId) {
    return request({
      url: `/detection/tasks/${taskId}/results`,
      method: 'get'
    })
  },

  getStatus(taskId) {
    return request({
      url: `/detection/tasks/${taskId}/status`,
      method: 'get'
    })
  },

  submitCorrection(instanceId, data) {
    return request({
      url: `/detection/instances/${instanceId}/corrections`,
      method: 'post',
      data
    })
  },

  getHistory(params) {
    return request({
      url: '/users/history',
      method: 'get',
      params
    })
  }
}
