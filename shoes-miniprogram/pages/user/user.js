// 用户中心页面逻辑
import { checkLogin, getUserInfo, clearUserInfo } from '../../utils/auth';

Page({
  data: {
    // 登录状态
    isLogin: false,
    // 用户信息
    userInfo: null,
    // 统计数据
    stats: {
      recognitionCount: 0,
      favoriteCount: 0,
      postCount: 0
    },
    // 缓存大小
    cacheSize: '0MB'
  },

  onLoad() {
    this.checkLoginStatus();
    this.calculateCacheSize();
  },

  onShow() {
    this.checkLoginStatus();
  },

  // 检查登录状态
  checkLoginStatus() {
    const isLogin = checkLogin();
    const userInfo = getUserInfo();
    
    this.setData({
      isLogin,
      userInfo
    });

    if (isLogin) {
      this.loadUserStats();
    }
  },

  // 加载用户统计
  loadUserStats() {
    // 从本地存储获取统计数据
    const history = wx.getStorageSync('recognitionHistory') || [];
    const favorites = wx.getStorageSync('favorites') || [];
    
    this.setData({
      'stats.recognitionCount': history.length,
      'stats.favoriteCount': favorites.length
    });
  },

  // 计算缓存大小
  calculateCacheSize() {
    try {
      const info = wx.getStorageInfoSync();
      const sizeInMB = (info.currentSize / 1024).toFixed(2);
      this.setData({
        cacheSize: `${sizeInMB}MB`
      });
    } catch (error) {
      console.error('获取缓存信息失败:', error);
    }
  },

  // 跳转到登录页
  goToLogin() {
    wx.navigateTo({
      url: '/pages/login/login'
    });
  },

  // 编辑资料
  editProfile() {
    wx.navigateTo({
      url: '/pages/profile-edit/profile-edit'
    });
  },

  // 跳转到识别记录
  goToHistory() {
    wx.navigateTo({
      url: '/pages/history/history'
    });
  },

  // 跳转到收藏
  goToFavorites() {
    wx.navigateTo({
      url: '/pages/favorites/favorites'
    });
  },

  // 跳转到附近店铺
  goToNearbyShops() {
    wx.navigateTo({
      url: '/pages/nearby-shops/nearby-shops'
    });
  },

  // 跳转到AI助手
  goToAIAssistant() {
    wx.navigateTo({
      url: '/pages/ai-assistant/ai-assistant'
    });
  },

  // 清除缓存
  clearCache() {
    wx.showModal({
      title: '清除缓存',
      content: '确定要清除所有缓存数据吗？',
      success: (res) => {
        if (res.confirm) {
          try {
            wx.clearStorageSync();
            wx.showToast({
              title: '清除成功',
              icon: 'success'
            });
            this.setData({ cacheSize: '0MB' });
          } catch (error) {
            wx.showToast({
              title: '清除失败',
              icon: 'none'
            });
          }
        }
      }
    });
  },

  // 关于我们
  aboutUs() {
    wx.showModal({
      title: '关于智能鞋类识别',
      content: '版本：1.0.0\n基于AI技术的智能鞋类识别与洗护建议小程序',
      showCancel: false
    });
  },

  // 退出登录
  logout() {
    wx.showModal({
      title: '退出登录',
      content: '确定要退出登录吗？',
      success: (res) => {
        if (res.confirm) {
          clearUserInfo();
          this.setData({
            isLogin: false,
            userInfo: null
          });
          wx.showToast({
            title: '已退出登录',
            icon: 'success'
          });
        }
      }
    });
  }
});
