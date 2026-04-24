// 社区模块API - 基于API文档
import { get, post } from '../utils/request';

// 获取帖子列表
export const getPosts = (params = {}) => {
  return get('/community/posts', params);
};

// 发布帖子
export const createPost = (data) => {
  return post('/community/posts', data);
};

// 获取帖子详情
export const getPostDetail = (postId) => {
  return get(`/community/posts/${postId}`);
};

// 点赞帖子
export const likePost = (postId) => {
  return post(`/community/posts/${postId}/like`);
};

// 评论帖子
export const commentPost = (data) => {
  return post('/community/comments', data);
};

// 获取评论列表
export const getComments = (postId, params = {}) => {
  return get(`/community/posts/${postId}/comments`, params);
};

export default {
  getPosts,
  createPost,
  getPostDetail,
  likePost,
  commentPost,
  getComments
};
