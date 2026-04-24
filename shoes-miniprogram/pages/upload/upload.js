// 上传识别页面逻辑 - 基于参考文档的UploadView功能
import { uploadImage, uploadBatchImages } from '../../api/recognition';

Page({
  data: {
    // 已选择的图片
    images: [],
    // 是否正在上传
    isUploading: false,
    // 上传进度
    progress: 0,
    // 进度状态文字
    progressStatus: '正在上传图片...',
    // 示例图片
    examples: [
      { id: 1, image: '/assets/images/example1.jpg', label: '运动鞋' },
      { id: 2, image: '/assets/images/example2.jpg', label: '皮鞋' },
      { id: 3, image: '/assets/images/example3.jpg', label: '帆布鞋' }
    ]
  },

  onLoad() {
    // 页面加载
  },

  // 选择图片
  chooseImage() {
    const remainingCount = 3 - this.data.images.length;
    if (remainingCount <= 0) {
      wx.showToast({
        title: '最多只能上传3张图片',
        icon: 'none'
      });
      return;
    }

    wx.showActionSheet({
      itemList: ['拍照', '从相册选择'],
      success: (res) => {
        const sourceType = res.tapIndex === 0 ? ['camera'] : ['album'];
        this.selectImage(sourceType, remainingCount);
      }
    });
  },

  // 选择图片实现
  selectImage(sourceType, count) {
    wx.chooseMedia({
      count: count,
      mediaType: ['image'],
      sourceType: sourceType,
      success: (res) => {
        const newImages = res.tempFiles.map(file => file.tempFilePath);
        this.setData({
          images: [...this.data.images, ...newImages]
        });
      },
      fail: (error) => {
        if (error.errMsg !== 'chooseMedia:fail cancel') {
          wx.showToast({
            title: '选择图片失败',
            icon: 'none'
          });
        }
      }
    });
  },

  // 预览图片
  previewImage(e) {
    const { index } = e.currentTarget.dataset;
    wx.previewImage({
      current: this.data.images[index],
      urls: this.data.images
    });
  },

  // 删除图片
  deleteImage(e) {
    const { index } = e.currentTarget.dataset;
    const images = this.data.images.filter((_, i) => i !== index);
    this.setData({ images });
  },

  // 旋转图片
  rotateImage() {
    wx.showToast({
      title: '旋转功能开发中',
      icon: 'none'
    });
  },

  // 清空图片
  clearImages() {
    wx.showModal({
      title: '提示',
      content: '确定要清空所有图片吗？',
      success: (res) => {
        if (res.confirm) {
          this.setData({ images: [] });
        }
      }
    });
  },

  // 开始识别
  async startRecognition() {
    if (this.data.images.length === 0) {
      wx.showToast({
        title: '请先选择图片',
        icon: 'none'
      });
      return;
    }

    this.setData({
      isUploading: true,
      progress: 0,
      progressStatus: '正在上传图片...'
    });

    try {
      let result;

      if (this.data.images.length === 1) {
        // 单图上传
        result = await this.uploadSingleImage();
      } else {
        // 批量上传
        result = await this.uploadBatchImages();
      }

      // 模拟进度更新
      this.simulateProgress(() => {
        // 跳转到结果页面
        wx.navigateTo({
          url: `/pages/result/result?taskId=${result.taskId || 'task_demo'}`
        });

        // 重置状态
        this.setData({
          isUploading: false,
          progress: 0,
          images: []
        });
      });

    } catch (error) {
      console.error('上传失败:', error);
      wx.showToast({
        title: error.message || '上传失败，请重试',
        icon: 'none'
      });
      this.setData({ isUploading: false });
    }
  },

  // 单图上传
  async uploadSingleImage() {
    // 实际API调用
    // return await uploadImage(this.data.images[0]);
    
    // 模拟上传
    return new Promise((resolve) => {
      setTimeout(() => {
        resolve({
          taskId: 'task_' + Date.now(),
          status: 'processing'
        });
      }, 1500);
    });
  },

  // 批量上传
  async uploadBatchImages() {
    // 实际API调用
    // return await uploadBatchImages(this.data.images);
    
    // 模拟上传
    return new Promise((resolve) => {
      setTimeout(() => {
        resolve({
          taskId: 'task_batch_' + Date.now(),
          status: 'processing'
        });
      }, 2000);
    });
  },

  // 模拟进度
  simulateProgress(callback) {
    let progress = 0;
    const interval = setInterval(() => {
      progress += Math.random() * 15;
      if (progress >= 100) {
        progress = 100;
        clearInterval(interval);
        
        this.setData({
          progress: 100,
          progressStatus: '识别完成！'
        });

        setTimeout(callback, 500);
      } else {
        const status = progress < 30 ? '正在上传图片...' : 
                      progress < 60 ? '正在分析鞋类类型...' :
                      progress < 80 ? '正在检测脏污程度...' : 
                      '正在生成洗护建议...';
        
        this.setData({
          progress: Math.floor(progress),
          progressStatus: status
        });
      }
    }, 300);
  },

  // 分享功能
  onShareAppMessage() {
    return {
      title: '智能鞋类识别',
      path: '/pages/upload/upload'
    };
  }
});
