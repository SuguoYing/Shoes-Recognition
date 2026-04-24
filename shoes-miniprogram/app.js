// 智能鞋类识别小程序 - 主应用文件
import { request, uploadFile } from './utils/request';
import { checkLogin, getToken, setToken, removeToken, getUserInfo, setUserInfo } from './utils/auth';

App({
  globalData: {
    userInfo: null,
    isLogin: false,
    systemInfo: null,
    location: null
  },

  onLaunch() {
    // 初始化系统信息
    this.initSystemInfo();
    
    // 检查登录状态
    this.checkLoginStatus();
    
    // 初始化地理位置
    this.initLocation();
    
    console.log('智能鞋类识别小程序启动');
  },

  onShow() {
    // 页面显示时更新登录状态
    this.checkLoginStatus();
  },

  // 初始化系统信息
  initSystemInfo() {
    try {
      const systemInfo = wx.getSystemInfoSync();
      this.globalData.systemInfo = systemInfo;
      
      // 设置自定义导航栏高度
      const menuButtonInfo = wx.getMenuButtonBoundingClientRect();
      const navBarHeight = (menuButtonInfo.top - systemInfo.statusBarHeight) * 2 + menuButtonInfo.height;
      this.globalData.navBarHeight = navBarHeight;
      this.globalData.statusBarHeight = systemInfo.statusBarHeight;
      this.globalData.menuButtonInfo = menuButtonInfo;
    } catch (error) {
      console.error('获取系统信息失败:', error);
    }
  },

  // 检查登录状态
  checkLoginStatus() {
    const isLogin = checkLogin();
    this.globalData.isLogin = isLogin;
    
    if (isLogin) {
      const userInfo = getUserInfo();
      this.globalData.userInfo = userInfo;
    }
  },

  // 初始化地理位置
  initLocation() {
    wx.getLocation({
      type: 'gcj02',
      success: (res) => {
        this.globalData.location = {
          latitude: res.latitude,
          longitude: res.longitude
        };
      },
      fail: (error) => {
        console.log('获取位置失败:', error);
      }
    });
  },

  // 更新用户信息
  updateUserInfo(userInfo) {
    this.globalData.userInfo = userInfo;
    this.globalData.isLogin = true;
    setUserInfo(userInfo);
  },

  // 退出登录
  logout() {
    this.globalData.userInfo = null;
    this.globalData.isLogin = false;
    removeToken();
    wx.removeStorageSync('userInfo');
  },

  // 全局请求方法
  request,
  uploadFile,

  // 全局工具方法
  utils: {
    // 格式化日期
    formatDate(date, format = 'YYYY-MM-DD') {
      const d = new Date(date);
      const year = d.getFullYear();
      const month = String(d.getMonth() + 1).padStart(2, '0');
      const day = String(d.getDate()).padStart(2, '0');
      const hour = String(d.getHours()).padStart(2, '0');
      const minute = String(d.getMinutes()).padStart(2, '0');
      const second = String(d.getSeconds()).padStart(2, '0');

      return format
        .replace('YYYY', year)
        .replace('MM', month)
        .replace('DD', day)
        .replace('HH', hour)
        .replace('mm', minute)
        .replace('ss', second);
    },

    // 防抖函数
    debounce(fn, delay = 300) {
      let timer = null;
      return function (...args) {
        if (timer) clearTimeout(timer);
        timer = setTimeout(() => {
          fn.apply(this, args);
        }, delay);
      };
    },

    // 节流函数
    throttle(fn, interval = 300) {
      let lastTime = 0;
      return function (...args) {
        const now = Date.now();
        if (now - lastTime >= interval) {
          lastTime = now;
          fn.apply(this, args);
        }
      };
    },

    // 显示提示
    showToast(title, icon = 'none', duration = 2000) {
      wx.showToast({
        title,
        icon,
        duration
      });
    },

    // 显示加载
    showLoading(title = '加载中...') {
      wx.showLoading({
        title,
        mask: true
      });
    },

    // 隐藏加载
    hideLoading() {
      wx.hideLoading();
    },

    // 显示确认框
    showModal(title, content) {
      return new Promise((resolve) => {
        wx.showModal({
          title,
          content,
          success: (res) => {
            resolve(res.confirm);
          }
        });
      });
    },

    // 预览图片
    previewImage(urls, current = 0) {
      wx.previewImage({
        urls: Array.isArray(urls) ? urls : [urls],
        current: Array.isArray(urls) ? urls[current] : urls
      });
    },

    // 选择图片
    chooseImage(options = {}) {
      return new Promise((resolve, reject) => {
        wx.chooseMedia({
          count: options.count || 1,
          mediaType: ['image'],
          sourceType: options.sourceType || ['album', 'camera'],
          success: (res) => {
            resolve(res.tempFiles);
          },
          fail: reject
        });
      });
    },

    // 保存图片到相册
    saveImageToPhotosAlbum(filePath) {
      return new Promise((resolve, reject) => {
        wx.saveImageToPhotosAlbum({
          filePath,
          success: resolve,
          fail: reject
        });
      });
    },

    // 获取缓存数据
    getCache(key) {
      try {
        const data = wx.getStorageSync(key);
        if (data && data.expireTime) {
          if (Date.now() > data.expireTime) {
            wx.removeStorageSync(key);
            return null;
          }
          return data.value;
        }
        return data;
      } catch (error) {
        console.error('获取缓存失败:', error);
        return null;
      }
    },

    // 设置缓存数据
    setCache(key, value, expireMinutes = 0) {
      try {
        let data = { value };
        if (expireMinutes > 0) {
          data.expireTime = Date.now() + expireMinutes * 60 * 1000;
        }
        wx.setStorageSync(key, data);
      } catch (error) {
        console.error('设置缓存失败:', error);
      }
    },

    // 清除缓存
    removeCache(key) {
      try {
        wx.removeStorageSync(key);
      } catch (error) {
        console.error('清除缓存失败:', error);
      }
    },

    // 清除所有缓存
    clearCache() {
      try {
        wx.clearStorageSync();
      } catch (error) {
        console.error('清除所有缓存失败:', error);
      }
    }
  }
});
