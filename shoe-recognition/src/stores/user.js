import { defineStore } from 'pinia'
import { authApi, userApi } from '@/api/user'
import { ElMessage } from 'element-plus'

export const useUserStore = defineStore('user', {
  state: () => ({
    accessToken: localStorage.getItem('accessToken') || '',
    refreshToken: localStorage.getItem('refreshToken') || '',
    userInfo: JSON.parse(localStorage.getItem('userInfo') || '{}'),
    historyList: [],
    historyTotal: 0,
    historyTotalPages: 0,
    favoritesList: [],
    favoritesTotal: 0,
  }),

  getters: {
    isLoggedIn: (state) => !!state.accessToken,
    isAdmin: (state) => state.userInfo.role >= 2,
    userStats: (state) => state.userInfo.stats || {
      total_detections: 0,
      total_favorites: 0,
      corrections_submitted: 0
    },
  },

  actions: {
    async register(registerData) {
      try {
        const res = await authApi.register(registerData)
        ElMessage.success('注册成功，请登录')
        return res
      } catch (error) {
        if (error.response?.data?.detail?.message) {
          ElMessage.error(error.response.data.detail.message)
        } else if (error.response?.data?.message) {
          ElMessage.error(error.response.data.message)
        } else {
          ElMessage.error('注册失败，请稍后重试')
        }
        throw error
      }
    },

    async login(loginData) {
      try {
        const res = await authApi.login(loginData)
        this.accessToken = res.data.access_token
        this.refreshToken = res.data.refresh_token
        this.userInfo = res.data.user
        localStorage.setItem('accessToken', res.data.access_token)
        localStorage.setItem('refreshToken', res.data.refresh_token)
        localStorage.setItem('userInfo', JSON.stringify(res.data.user))
        ElMessage.success('登录成功')
        return res
      } catch (error) {
        if (error.response?.status === 401) {
          ElMessage.error('用户名或密码错误')
        } else if (error.response?.data?.message) {
          ElMessage.error(error.response.data.message)
        } else {
          ElMessage.error('登录失败，请稍后重试')
        }
        throw error
      }
    },

    async logout() {
      try {
        await authApi.logout()
      } catch (error) {
        console.error('登出请求失败:', error)
      } finally {
        this.accessToken = ''
        this.refreshToken = ''
        this.userInfo = {}
        this.historyList = []
        this.favoritesList = []
        localStorage.removeItem('accessToken')
        localStorage.removeItem('refreshToken')
        localStorage.removeItem('userInfo')
        ElMessage.success('已退出登录')
      }
    },

    async refreshAccessToken() {
      try {
        const res = await authApi.refreshToken()
        this.accessToken = res.data.access_token
        localStorage.setItem('accessToken', res.data.access_token)
        return res
      } catch (error) {
        this.logout()
        throw error
      }
    },

    async getCurrentUser() {
      try {
        const res = await authApi.getCurrentUser()
        this.userInfo = res.data
        localStorage.setItem('userInfo', JSON.stringify(res.data))
        return res
      } catch (error) {
        throw error
      }
    },

    async initUserInfo() {
      // 如果已登录但 userInfo 缺少 role，自动获取完整信息
      if (this.isLoggedIn && !this.userInfo.role) {
        try {
          await this.getCurrentUser()
        } catch (error) {
          console.error('获取用户信息失败:', error)
        }
      }
    },

    async updatePassword(data) {
      try {
        const res = await authApi.updatePassword(data)
        ElMessage.success('密码修改成功')
        return res
      } catch (error) {
        throw error
      }
    },

    async resetPassword(data) {
      try {
        const res = await authApi.resetPassword(data)
        ElMessage.success('重置链接已发送至邮箱')
        return res
      } catch (error) {
        throw error
      }
    },

    async getProfile() {
      try {
        const res = await userApi.getProfile()
        this.userInfo = res.data
        localStorage.setItem('userInfo', JSON.stringify(res.data))
        return res
      } catch (error) {
        throw error
      }
    },

    async updateProfile(data) {
      try {
        const res = await userApi.updateProfile(data)
        this.userInfo = { ...this.userInfo, ...res.data }
        localStorage.setItem('userInfo', JSON.stringify(this.userInfo))
        ElMessage.success('资料更新成功')
        return res
      } catch (error) {
        throw error
      }
    },

    async updateUserInfo(data) {
      try {
        const res = await userApi.updateProfile(data)
        this.userInfo = { ...this.userInfo, ...res.data }
        localStorage.setItem('userInfo', JSON.stringify(this.userInfo))
        ElMessage.success('资料更新成功')
        return res
      } catch (error) {
        throw error
      }
    },

    async uploadAvatar(data) {
      try {
        const res = await userApi.uploadAvatar(data)
        this.userInfo.avatar_url = res.data.avatar_url
        localStorage.setItem('userInfo', JSON.stringify(this.userInfo))
        ElMessage.success('头像上传成功')
        return res
      } catch (error) {
        throw error
      }
    },

    async getHistory(params = {}) {
      try {
        const res = await userApi.getHistory({
          page: params.page || 1,
          page_size: params.page_size || 20,
          start_date: params.start_date,
          end_date: params.end_date,
          status: params.status,
        })
        this.historyList = res.data.items || []
        this.historyTotal = res.data.total || 0
        this.historyTotalPages = res.data.total_pages || 0
        return res
      } catch (error) {
        throw error
      }
    },

    async addFavorite(data) {
      try {
        const res = await userApi.addFavorite(data)
        // 将新收藏添加到列表中，以便立即更新UI
        const newFavorite = {
          favorite_id: res.data.favorite_id,
          instance_id: data.instance_id,
          created_at: res.data.created_at,
          shoe_info: null, // 稍后刷新时会获取完整信息
          remark: data.remark || ''
        }
        this.favoritesList.unshift(newFavorite)
        this.favoritesTotal += 1
        ElMessage.success('收藏成功')
        return res
      } catch (error) {
        throw error
      }
    },

    async getFavorites(params = {}) {
      try {
        const res = await userApi.getFavorites({
          page: params.page || 1,
          page_size: params.page_size || 20,
        })
        this.favoritesList = res.data.items || []
        this.favoritesTotal = res.data.total || 0
        return res
      } catch (error) {
        throw error
      }
    },

    async removeFavorite(favoriteId) {
      try {
        const res = await userApi.removeFavorite(favoriteId)
        this.favoritesList = this.favoritesList.filter(item => item.favorite_id !== favoriteId)
        this.favoritesTotal = Math.max(0, this.favoritesTotal - 1)
        ElMessage.success('已取消收藏')
        return res
      } catch (error) {
        throw error
      }
    },

    async updateFavoriteRemark(favoriteId, data) {
      try {
        const res = await userApi.updateFavoriteRemark(favoriteId, data)
        const index = this.favoritesList.findIndex(item => item.favorite_id === favoriteId)
        if (index !== -1) {
          this.favoritesList[index].remark = data.remark
        }
        ElMessage.success('备注更新成功')
        return res
      } catch (error) {
        throw error
      }
    },

    async toggleVisibility(taskId, isPublic) {
      try {
        const res = await userApi.toggleVisibility(taskId, isPublic)
        return res
      } catch (error) {
        throw error
      }
    },

    async getCommunity(params = {}) {
      try {
        const res = await userApi.getCommunity(params)
        return res
      } catch (error) {
        throw error
      }
    },
  },
})
