// 识别结果页面逻辑 - 基于参考文档的ResultView功能
import { getRecognitionResult, submitCorrection } from '../../api/recognition';

Page({
  data: {
    // 任务ID
    taskId: '',
    // 识别结果
    result: {
      taskId: '',
      imageUrl: '/assets/images/shoe-demo1.jpg',
      shoeType: '运动鞋',
      shoeTypeConfidence: 95.5,
      brand: 'Nike',
      brandConfidence: 88.2,
      color: '白色',
      material: '网布',
      materialConfidence: 92.1,
      dirtLevel: 'light',
      dirtAreas: [
        { x: 0.2, y: 0.3, width: 0.1, height: 0.1, confidence: 85.5 }
      ],
      boundingBoxes: [
        { x: 0.1, y: 0.1, width: 0.8, height: 0.8, label: '运动鞋', confidence: 95.5 }
      ],
      processingTime: 1200,
      status: 'completed'
    },
    // 脏污程度文本
    dirtLevelText: '轻度脏污',
    // 相似推荐
    similarShoes: [
      { id: 1, name: 'Air Max 90', type: '运动鞋', image: '/assets/images/similar1.jpg' },
      { id: 2, name: 'Air Force 1', type: '运动鞋', image: '/assets/images/similar2.jpg' },
      { id: 3, name: 'Zoom Fly', type: '跑鞋', image: '/assets/images/similar3.jpg' }
    ],
    // 校正表单
    correctType: '',
    correctMaterial: '',
    feedback: '',
    // 选项
    shoeTypes: ['运动鞋', '皮鞋', '帆布鞋', '凉鞋', '靴子', '休闲鞋'],
    materials: ['网布', '皮革', '帆布', '合成材料', '绒面革', '橡胶']
  },

  onLoad(options) {
    const { taskId } = options;
    if (taskId) {
      this.setData({ taskId });
      this.loadResult(taskId);
    }
    this.updateDirtLevelText();
  },

  // 加载识别结果
  async loadResult(taskId) {
    try {
      wx.showLoading({ title: '加载中...' });
      
      // 实际API调用
      // const result = await getRecognitionResult(taskId);
      // this.setData({ result });
      
      // 模拟数据
      await new Promise(resolve => setTimeout(resolve, 500));
      
      this.updateDirtLevelText();
      wx.hideLoading();
    } catch (error) {
      wx.hideLoading();
      wx.showToast({
        title: '加载失败',
        icon: 'none'
      });
    }
  },

  // 更新脏污程度文本
  updateDirtLevelText() {
    const levelMap = {
      'light': '轻度脏污',
      'medium': '中度脏污',
      'heavy': '重度脏污'
    };
    this.setData({
      dirtLevelText: levelMap[this.data.result.dirtLevel] || '未知'
    });
  },

  // 预览图片
  previewImage() {
    wx.previewImage({
      urls: [this.data.result.imageUrl]
    });
  },

  // 跳转到洗护建议
  goToAdvice() {
    const { shoeType, material, dirtLevel } = this.data.result;
    wx.navigateTo({
      url: `/pages/advice/advice?shoeType=${shoeType}&material=${material}&dirtLevel=${dirtLevel}`
    });
  },

  // 类型选择
  onTypeChange(e) {
    const index = e.detail.value;
    this.setData({
      correctType: this.data.shoeTypes[index]
    });
  },

  // 材质选择
  onMaterialChange(e) {
    const index = e.detail.value;
    this.setData({
      correctMaterial: this.data.materials[index]
    });
  },

  // 反馈输入
  onFeedbackInput(e) {
    this.setData({
      feedback: e.detail.value
    });
  },

  // 提交校正
  async submitCorrection() {
    if (!this.data.correctType && !this.data.correctMaterial) {
      wx.showToast({
        title: '请至少选择一项进行校正',
        icon: 'none'
      });
      return;
    }

    try {
      wx.showLoading({ title: '提交中...' });

      const data = {
        taskId: this.data.taskId,
        correctType: this.data.correctType,
        correctMaterial: this.data.correctMaterial,
        feedback: this.data.feedback
      };

      // 实际API调用
      // await submitCorrection(data);

      // 模拟提交
      await new Promise(resolve => setTimeout(resolve, 1000));

      wx.hideLoading();
      wx.showToast({
        title: '提交成功，感谢您的反馈',
        icon: 'success'
      });

      // 重置表单
      this.setData({
        correctType: '',
        correctMaterial: '',
        feedback: ''
      });
    } catch (error) {
      wx.hideLoading();
      wx.showToast({
        title: '提交失败',
        icon: 'none'
      });
    }
  },

  // 保存结果
  saveResult() {
    wx.showModal({
      title: '保存结果',
      content: '是否保存识别结果到本地？',
      success: (res) => {
        if (res.confirm) {
          // 保存到历史记录
          const history = wx.getStorageSync('recognitionHistory') || [];
          history.unshift({
            ...this.data.result,
            saveTime: new Date().toISOString()
          });
          wx.setStorageSync('recognitionHistory', history.slice(0, 50));

          wx.showToast({
            title: '保存成功',
            icon: 'success'
          });
        }
      }
    });
  },

  // 分享功能
  onShareAppMessage() {
    return {
      title: `智能识别结果：${this.data.result.shoeType}`,
      path: `/pages/result/result?taskId=${this.data.taskId}`,
      imageUrl: this.data.result.imageUrl
    };
  }
});
