// 请求封装 - 基于API文档
const BASE_URL = 'https://api.example.com'; // 替换为实际API地址

// 请求拦截器
const requestInterceptor = (options) => {
  // 添加token
  const token = wx.getStorageSync('token');
  if (token) {
    options.header = {
      ...options.header,
      'Authorization': `Bearer ${token}`
    };
  }
  
  // 默认Content-Type
  if (!options.header['Content-Type']) {
    options.header['Content-Type'] = 'application/json';
  }
  
  return options;
};

// 响应拦截器
const responseInterceptor = (response) => {
  const { statusCode, data } = response;
  
  // 请求成功
  if (statusCode >= 200 && statusCode < 300) {
    // 业务逻辑成功
    if (data.code === 200) {
      return data.data;
    }
    
    // 业务逻辑错误
    throw new Error(data.message || '请求失败');
  }
  
  // 未授权
  if (statusCode === 401) {
    wx.removeStorageSync('token');
    wx.showToast({
      title: '登录已过期，请重新登录',
      icon: 'none'
    });
    setTimeout(() => {
      wx.navigateTo({
        url: '/pages/login/login'
      });
    }, 1500);
    throw new Error('未授权');
  }
  
  // 其他错误
  throw new Error(`请求失败: ${statusCode}`);
};

// 通用请求方法
export const request = (options) => {
  return new Promise((resolve, reject) => {
    // 应用请求拦截器
    options = requestInterceptor(options);
    
    // 显示加载
    if (options.loading !== false) {
      wx.showLoading({
        title: options.loadingText || '加载中...',
        mask: true
      });
    }
    
    wx.request({
      url: `${BASE_URL}${options.url}`,
      method: options.method || 'GET',
      data: options.data,
      header: options.header,
      timeout: options.timeout || 30000,
      success: (response) => {
        try {
          const result = responseInterceptor(response);
          resolve(result);
        } catch (error) {
          reject(error);
        }
      },
      fail: (error) => {
        console.error('请求失败:', error);
        wx.showToast({
          title: '网络错误，请检查网络连接',
          icon: 'none'
        });
        reject(error);
      },
      complete: () => {
        if (options.loading !== false) {
          wx.hideLoading();
        }
      }
    });
  });
};

// GET请求
export const get = (url, params = {}, options = {}) => {
  // 构建查询字符串
  const queryString = Object.keys(params)
    .map(key => `${encodeURIComponent(key)}=${encodeURIComponent(params[key])}`)
    .join('&');
  
  const fullUrl = queryString ? `${url}?${queryString}` : url;
  
  return request({
    url: fullUrl,
    method: 'GET',
    ...options
  });
};

// POST请求
export const post = (url, data = {}, options = {}) => {
  return request({
    url,
    method: 'POST',
    data,
    ...options
  });
};

// PUT请求
export const put = (url, data = {}, options = {}) => {
  return request({
    url,
    method: 'PUT',
    data,
    ...options
  });
};

// DELETE请求
export const del = (url, data = {}, options = {}) => {
  return request({
    url,
    method: 'DELETE',
    data,
    ...options
  });
};

// 文件上传
export const uploadFile = (url, filePath, options = {}) => {
  return new Promise((resolve, reject) => {
    const token = wx.getStorageSync('token');
    
    if (options.loading !== false) {
      wx.showLoading({
        title: options.loadingText || '上传中...',
        mask: true
      });
    }
    
    wx.uploadFile({
      url: `${BASE_URL}${url}`,
      filePath,
      name: options.name || 'file',
      formData: options.formData || {},
      header: {
        'Authorization': token ? `Bearer ${token}` : ''
      },
      success: (response) => {
        try {
          const data = JSON.parse(response.data);
          if (data.code === 200) {
            resolve(data.data);
          } else {
            throw new Error(data.message || '上传失败');
          }
        } catch (error) {
          reject(error);
        }
      },
      fail: (error) => {
        console.error('上传失败:', error);
        wx.showToast({
          title: '上传失败，请重试',
          icon: 'none'
        });
        reject(error);
      },
      complete: () => {
        if (options.loading !== false) {
          wx.hideLoading();
        }
      }
    });
  });
};

// 批量上传文件
export const uploadFiles = (url, filePaths, options = {}) => {
  const uploadPromises = filePaths.map((filePath, index) => {
    return uploadFile(url, filePath, {
      ...options,
      name: `file${index}`,
      loading: false
    });
  });
  
  return Promise.all(uploadPromises);
};

export default {
  request,
  get,
  post,
  put,
  del,
  uploadFile,
  uploadFiles
};
