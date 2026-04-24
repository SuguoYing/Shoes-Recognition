// 识别模块API - 基于API文档
import { get, post } from '../utils/request';
import { uploadFile, uploadFiles as uploadFilesRequest } from '../utils/request';

// 上传图片识别
export const uploadImage = (filePath) => {
  return uploadFile('/recognition/upload', filePath);
};

// 批量上传
export const uploadBatchImages = (filePaths) => {
  return uploadFilesRequest('/recognition/batch-upload', filePaths);
};

// 获取识别结果
export const getRecognitionResult = (taskId) => {
  return get(`/recognition/result/${taskId}`);
};

// 获取识别进度
export const getRecognitionProgress = (taskId) => {
  return get(`/recognition/progress/${taskId}`);
};

// 提交校正
export const submitCorrection = (data) => {
  return post('/recognition/correction', data);
};

// 获取历史记录
export const getHistoryList = (params = {}) => {
  return get('/recognition/history', params);
};

export default {
  uploadImage,
  uploadBatchImages,
  getRecognitionResult,
  getRecognitionProgress,
  submitCorrection,
  getHistoryList
};
