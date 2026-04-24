// 用户认证相关工具函数

const TOKEN_KEY = 'token';
const USER_INFO_KEY = 'userInfo';
const TOKEN_EXPIRE_KEY = 'tokenExpire';

// 获取token
export const getToken = () => {
  return wx.getStorageSync(TOKEN_KEY);
};

// 设置token
export const setToken = (token, expireMinutes = 1440) => {
  wx.setStorageSync(TOKEN_KEY, token);
  // 设置过期时间
  const expireTime = Date.now() + expireMinutes * 60 * 1000;
  wx.setStorageSync(TOKEN_EXPIRE_KEY, expireTime);
};

// 移除token
export const removeToken = () => {
  wx.removeStorageSync(TOKEN_KEY);
  wx.removeStorageSync(TOKEN_EXPIRE_KEY);
};

// 检查token是否过期
export const isTokenExpired = () => {
  const expireTime = wx.getStorageSync(TOKEN_EXPIRE_KEY);
  if (!expireTime) return true;
  return Date.now() > expireTime;
};

// 检查登录状态
export const checkLogin = () => {
  const token = getToken();
  if (!token) return false;
  if (isTokenExpired()) {
    removeToken();
    return false;
  }
  return true;
};

// 获取用户信息
export const getUserInfo = () => {
  return wx.getStorageSync(USER_INFO_KEY);
};

// 设置用户信息
export const setUserInfo = (userInfo) => {
  wx.setStorageSync(USER_INFO_KEY, userInfo);
};

// 清除用户信息
export const clearUserInfo = () => {
  wx.removeStorageSync(USER_INFO_KEY);
  removeToken();
};

// 登录拦截器 - 需要登录的页面调用
export const requireLogin = (callback) => {
  if (checkLogin()) {
    callback && callback();
    return true;
  } else {
    wx.showModal({
      title: '提示',
      content: '请先登录',
      confirmText: '去登录',
      success: (res) => {
        if (res.confirm) {
          wx.navigateTo({
            url: '/pages/login/login'
          });
        }
      }
    });
    return false;
  }
};

// 获取微信用户信息
export const getWxUserProfile = () => {
  return new Promise((resolve, reject) => {
    wx.getUserProfile({
      desc: '用于完善用户资料',
      success: (res) => {
        resolve(res.userInfo);
      },
      fail: (error) => {
        reject(error);
      }
    });
  });
};

// 微信登录获取code
export const wxLogin = () => {
  return new Promise((resolve, reject) => {
    wx.login({
      success: (res) => {
        if (res.code) {
          resolve(res.code);
        } else {
          reject(new Error('获取微信登录code失败'));
        }
      },
      fail: reject
    });
  });
};

export default {
  getToken,
  setToken,
  removeToken,
  isTokenExpired,
  checkLogin,
  getUserInfo,
  setUserInfo,
  clearUserInfo,
  requireLogin,
  getWxUserProfile,
  wxLogin
};
