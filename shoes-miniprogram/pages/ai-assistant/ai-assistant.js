// AI助手页面逻辑
Page({
  data: {
    // 消息列表
    messages: [],
    // 输入值
    inputValue: '',
    // 滚动到的视图
    scrollToView: '',
    // 显示快捷问题
    showQuickQuestions: true,
    // 快捷问题
    quickQuestions: [
      '如何清洗小白鞋？',
      '皮鞋怎么保养？',
      '帆布鞋发黄怎么办？',
      '运动鞋有异味怎么处理？',
      '推荐附近的洗鞋店'
    ]
  },

  onLoad() {
    // 页面加载
  },

  // 输入处理
  onInput(e) {
    this.setData({
      inputValue: e.detail.value
    });
  },

  // 发送消息
  sendMessage() {
    const content = this.data.inputValue.trim();
    if (!content) return;

    // 添加用户消息
    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: content
    };

    this.setData({
      messages: [...this.data.messages, userMessage],
      inputValue: '',
      showQuickQuestions: false,
      scrollToView: `msg-${userMessage.id}`
    });

    // 模拟AI回复
    this.simulateAIResponse(content);
  },

  // 发送快捷问题
  sendQuickQuestion(e) {
    const { question } = e.currentTarget.dataset;
    this.setData({ inputValue: question });
    this.sendMessage();
  },

  // 模拟AI回复
  simulateAIResponse(userContent) {
    setTimeout(() => {
      let aiResponse = '';
      let actions = [];

      // 简单的关键词匹配
      if (userContent.includes('小白鞋') || userContent.includes('清洗')) {
        aiResponse = '清洗小白鞋的建议：\n\n1. 先用软毛刷去除表面灰尘\n2. 用牙膏或小苏打加水调成糊状\n3. 用软毛刷蘸取轻轻刷洗\n4. 用湿布擦拭干净\n5. 放在阴凉通风处晾干\n\n⚠️ 注意：避免阳光直射，防止发黄';
        actions = ['查看详细方案', '推荐清洗工具'];
      } else if (userContent.includes('皮鞋') || userContent.includes('保养')) {
        aiResponse = '皮鞋保养要点：\n\n1. 定期使用鞋撑保持鞋型\n2. 每周用鞋油护理一次\n3. 避免雨水浸泡\n4. 不穿时放入鞋盒保存\n5. 使用鞋拔穿脱，保护后跟';
        actions = ['推荐鞋油品牌', '附近修鞋店'];
      } else if (userContent.includes('发黄')) {
        aiResponse = '处理帆布鞋发黄的方法：\n\n1. 用牙膏涂抹发黄处\n2. 用牙刷轻轻刷洗\n3. 清水冲洗干净\n4. 用白纸包裹晾干\n\n预防发黄：避免暴晒，存放在干燥处';
      } else if (userContent.includes('异味')) {
        aiResponse = '去除运动鞋异味的方法：\n\n1. 使用活性炭包放入鞋内\n2. 喷洒酒精消毒除味\n3. 定期更换鞋垫\n4. 保持鞋子干燥\n5. 不穿时放在通风处';
        actions = ['推荐除味产品'];
      } else if (userContent.includes('洗鞋店') || userContent.includes('附近')) {
        aiResponse = '我可以帮您查找附近的洗鞋店。请允许我获取您的位置信息，以便为您推荐最近的店铺。';
        actions = ['获取位置', '手动输入地址'];
      } else {
        aiResponse = '感谢您的提问！关于"' + userContent + '"，我建议您：\n\n1. 可以使用我们的智能识别功能，拍照获取专业洗护建议\n2. 查看社区中其他用户的经验分享\n3. 咨询附近的洗鞋店\n\n需要我帮您做什么吗？';
        actions = ['去识别', '查看社区'];
      }

      const aiMessage = {
        id: Date.now(),
        type: 'ai',
        content: aiResponse,
        actions: actions
      };

      this.setData({
        messages: [...this.data.messages, aiMessage],
        scrollToView: `msg-${aiMessage.id}`
      });
    }, 1000);
  },

  // 处理动作按钮
  handleAction(e) {
    const { action } = e.currentTarget.dataset;
    
    if (action === '去识别' || action === '查看详细方案') {
      wx.switchTab({
        url: '/pages/upload/upload'
      });
    } else if (action === '查看社区') {
      wx.switchTab({
        url: '/pages/community/community'
      });
    } else if (action === '获取位置' || action === '附近修鞋店') {
      wx.navigateTo({
        url: '/pages/nearby-shops/nearby-shops'
      });
    } else {
      // 其他动作处理
      wx.showToast({
        title: '功能开发中',
        icon: 'none'
      });
    }
  },

  // 选择图片
  chooseImage() {
    wx.chooseMedia({
      count: 1,
      mediaType: ['image'],
      sourceType: ['album', 'camera'],
      success: (res) => {
        const tempFilePath = res.tempFiles[0].tempFilePath;
        
        // 添加图片消息
        const imageMessage = {
          id: Date.now(),
          type: 'image',
          content: tempFilePath
        };

        this.setData({
          messages: [...this.data.messages, imageMessage],
          showQuickQuestions: false,
          scrollToView: `msg-${imageMessage.id}`
        });

        // 模拟AI识别图片
        setTimeout(() => {
          const aiMessage = {
            id: Date.now() + 1,
            type: 'ai',
            content: '收到您的图片！我可以帮您：\n\n1. 识别鞋子类型和材质\n2. 分析脏污程度\n3. 推荐洗护方案\n\n正在分析中，请稍候...',
            actions: ['开始识别', '重新拍照']
          };

          this.setData({
            messages: [...this.data.messages, aiMessage],
            scrollToView: `msg-${aiMessage.id}`
          });
        }, 500);
      }
    });
  },

  // 预览图片
  previewImage(e) {
    const { src } = e.currentTarget.dataset;
    wx.previewImage({
      urls: [src]
    });
  },

  // 切换快捷问题显示
  toggleQuickQuestions() {
    this.setData({
      showQuickQuestions: !this.data.showQuickQuestions
    });
  }
});
