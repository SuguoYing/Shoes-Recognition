import { defineStore } from 'pinia'
import { detectionApi, recognitionApi, historyApi } from '@/api/recognition'

export const useRecognitionStore = defineStore('recognition', {
  state: () => ({
    currentTask: null,
    taskStatus: null,
    taskResults: null,
    recognitionHistory: [],
    uploadProgress: 0,
    currentStage: '',
    stageMessage: ''
  }),

  getters: {
    isProcessing: (state) => {
      return state.taskStatus?.status === 'processing'
    },
    isCompleted: (state) => {
      return state.taskStatus?.status === 'completed'
    },
    isFailed: (state) => {
      return state.taskStatus?.status === 'failed'
    }
  },

  actions: {
    async submitTask(data) {
      try {
        this.uploadProgress = 0
        this.currentStage = 'upload'
        this.stageMessage = '正在上传图片...'
        const res = await detectionApi.submitTask(data)
        this.currentTask = res.data
        return res
      } catch (error) {
        throw error
      }
    },

    async uploadImage(file, supplements = {}) {
      try {
        this.uploadProgress = 0
        this.currentStage = 'upload'
        this.stageMessage = '正在上传图片...'
        const res = await recognitionApi.uploadImage(file)
        this.currentTask = res.data
        return res
      } catch (error) {
        throw error
      }
    },

    async getTaskStatus(taskId) {
      try {
        console.log('查询任务状态', taskId)
        const res = await detectionApi.getTaskStatus(taskId)
        this.taskStatus = res.data
        if (res.data.stage) {
          this.currentStage = res.data.stage
        }
        if (res.data.stage_message) {
          this.stageMessage = res.data.stage_message
        }
        if (res.data.progress !== undefined) {
          this.uploadProgress = res.data.progress
        }
        return res
      } catch (error) {
        throw error
      }
    },

    async getTaskResults(taskId, includeRaw = false) {
      try {
        const res = await detectionApi.getTaskResults(taskId, includeRaw)
        this.taskResults = res.data
        this.currentTask = res.data
        return res
      } catch (error) {
        throw error
      }
    },

    async getResult(taskId) {
      try {
        const res = await recognitionApi.getResult(taskId)
        this.currentTask = res.data
        this.taskResults = res.data
        return res
      } catch (error) {
        throw error
      }
    },

    async cancelTask(taskId) {
      try {
        const res = await detectionApi.cancelTask(taskId)
        this.taskStatus = { ...this.taskStatus, status: 'cancelled' }
        return res
      } catch (error) {
        throw error
      }
    },

    async submitFeedback(taskId, data) {
      try {
        const res = await detectionApi.submitFeedback(taskId, data)
        return res
      } catch (error) {
        throw error
      }
    },

    async submitCorrection(instanceId, data) {
      try {
        const res = await detectionApi.submitCorrection(instanceId, data)
        return res
      } catch (error) {
        throw error
      }
    },

    async getHistory(params) {
      try {
        const res = await historyApi.getHistory(params)
        this.recognitionHistory = res.data?.items || res.data || []
        return res
      } catch (error) {
        throw error
      }
    },

    async pollTaskStatus(taskId, callback, defaultInterval = 3000, llmInterval = 10000, maxAttempts = 200) {
      let attempts = 0
      let currentInterval = defaultInterval
      
      const poll = async () => {
        try {
          const res = await this.getTaskStatus(taskId)
          const status = res.data.status
          const stage = res.data.stage

          // 根据阶段调整轮询间隔
          if (stage === 'llm_generation') {
            currentInterval = llmInterval  // LLM阶段使用10秒间隔
          } else {
            currentInterval = defaultInterval  // 其他阶段使用默认间隔
          }

          if (callback) {
            callback(res.data)
          }

          if (status === 'completed' || status === 'failed' || status === 'cancelled') {
            return res
          }

          attempts++
          if (attempts < maxAttempts) {
            await new Promise(resolve => setTimeout(resolve, currentInterval))
            return poll()
          } else {
            throw new Error('轮询超时')
          }
        } catch (error) {
          // 如果是轮询超时，提供更详细的信息
          if (error.message === '轮询超时') {
            console.warn(`任务 ${taskId} 轮询超时，已尝试 ${maxAttempts} 次`)
          }
          throw error
        }
      }
      return poll()
    },

    clearCurrentTask() {
      this.currentTask = null
      this.taskStatus = null
      this.taskResults = null
      this.uploadProgress = 0
      this.currentStage = ''
      this.stageMessage = ''
    }
  }
})
