// 用户模块API - 基于API文档
import { get, post, put } from '../utils/request';

// 用户登录
export const login = (data) => {
  return post('/user/login', data);
};

// 用户注册
export const register = (data) => {
  return post('/user/register', data);
};

// 获取用户信息
export const getUserInfo = () => {
  return get('/user/info');
};

// 更新用户信息
export const updateUserInfo = (data) => {
  return put('/user/info', data);
};

// 微信登录
export const wxLogin = (code) => {
  return post('/user/wx-login', { code });
};

// 绑定手机号
export const bindPhone = (data) => {
  return post('/user/bind-phone', data);
};

export default {
  login,
  register,
  getUserInfo,
  updateUserInfo,
  wxLogin,
  bindPhone
};
