import request from '@/utils/request'

export const authApi = {
  register(data) {
    return request({
      url: '/auth/register',
      method: 'post',
      data,
    })
  },

  login(data) {
    return request({
      url: '/auth/login',
      method: 'post',
      data,
    })
  },

  logout() {
    return request({
      url: '/auth/logout',
      method: 'post',
    })
  },

  refreshToken() {
    return request({
      url: '/auth/refresh',
      method: 'post',
    })
  },

  getCurrentUser() {
    return request({
      url: '/auth/me',
      method: 'get',
    })
  },

  updatePassword(data) {
    return request({
      url: '/auth/password',
      method: 'put',
      data,
    })
  },

  resetPassword(data) {
    return request({
      url: '/auth/password/reset',
      method: 'post',
      data,
    })
  },
}

export const userApi = {
  getProfile() {
    return request({
      url: '/users/profile',
      method: 'get',
    })
  },

  updateProfile(data) {
    return request({
      url: '/users/profile',
      method: 'put',
      data,
    })
  },

  uploadAvatar(data) {
    return request({
      url: '/users/avatar',
      method: 'post',
      data,
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
  },

  getHistory(params) {
    return request({
      url: '/users/history',
      method: 'get',
      params: {
        page: params.page || 1,
        page_size: params.page_size || 20,
        ...params,
      },
    })
  },

  addFavorite(data) {
    return request({
      url: '/users/favorites',
      method: 'post',
      data,
    })
  },

  getFavorites(params) {
    return request({
      url: '/users/favorites',
      method: 'get',
      params: {
        page: params.page || 1,
        page_size: params.page_size || 20,
        ...params,
      },
    })
  },

  removeFavorite(favoriteId) {
    return request({
      url: `/users/favorites/${favoriteId}`,
      method: 'delete',
    })
  },

  updateFavoriteRemark(favoriteId, data) {
    return request({
      url: `/users/favorites/${favoriteId}`,
      method: 'put',
      data,
    })
  },

  toggleVisibility(taskId, isPublic) {
    return request({
      url: `/users/history/${taskId}/visibility`,
      method: 'patch',
      params: { is_public: isPublic },
    })
  },

  getCommunity(params) {
    return request({
      url: '/users/community',
      method: 'get',
      params: {
        page: params.page || 1,
        page_size: params.page_size || 20,
        ...params,
      },
    })
  },
}
