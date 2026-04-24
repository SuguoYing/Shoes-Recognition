// 洗护建议模块API - 基于API文档
import { get, post } from '../utils/request';

// 获取洗涤建议
export const getWashingAdvice = (params) => {
  return get('/advice/washing', params);
};

// 收藏洗涤方案
export const addToFavorites = (planId) => {
  return post(`/advice/plan/${planId}/favorite`);
};

// 获取收藏列表
export const getFavorites = () => {
  return get('/advice/favorites');
};

// 获取附近洗鞋店
export const getNearbyShops = (params) => {
  return get('/advice/nearby-shops', params);
};

// 评价洗涤建议
export const rateAdvice = (data) => {
  return post('/advice/rate', data);
};

export default {
  getWashingAdvice,
  addToFavorites,
  getFavorites,
  getNearbyShops,
  rateAdvice
};
