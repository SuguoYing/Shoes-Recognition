// 首页逻辑 - 基于参考文档的HomeView功能
import { getHistoryList } from '../../api/recognition';
import { getPosts } from '../../api/community';

Page({
  data: {
    // 统计数据
    stats: {
      recognitionCount: '12,580',
      accuracy: '95.8',
      userCount: '8,920'
    },
    // 最近识别记录
    recentHistory: [],
    // 热门帖子
    hotPosts: [],
    // 加载状态
    loading: false
  },

  onLoad() {
    this.loadData();
  },

  onShow() {
    // 每次显示页面时刷新数据
    this.loadRecentHistory();
  },

  onPullDownRefresh() {
    this.loadData().finally(() => {
      wx.stopPullDownRefresh();
    });
  },

  // 加载页面数据
  async loadData() {
    this.setData({ loading: true });
    
    try {
      await Promise.all([
        this.loadRecentHistory(),
        this.loadHotPosts()
      ]);
    } catch (error) {
      console.error('加载数据失败:', error);
    } finally {
      this.setData({ loading: false });
    }
  },

  // 加载最近识别记录
  async loadRecentHistory() {
    try {
      // 模拟数据，实际应从API获取
      const mockHistory = [
        {
          id: 1,
          taskId: 'task_001',
          imageUrl: '/assets/images/shoe-demo1.jpg',
          shoeType: '运动鞋',
          brand: 'Nike',
          confidence: 95.5,
          createTime: '2小时前'
        },
        {
          id: 2,
          taskId: 'task_002',
          imageUrl: '/assets/images/shoe-demo2.jpg',
          shoeType: '皮鞋',
          brand: 'Clarks',
          confidence: 88.2,
          createTime: '昨天'
        },
        {
          id: 3,
          taskId: 'task_003',
          imageUrl: '/assets/images/shoe-demo3.jpg',
          shoeType: '帆布鞋',
          brand: 'Converse',
          confidence: 92.1,
          createTime: '3天前'
        }
      ];

      // 实际API调用
      // const result = await getHistoryList({ page: 1, size: 3 });
      // this.setData({ recentHistory: result.list || [] });
      
      this.setData({ recentHistory: mockHistory });
    } catch (error) {
      console.error('加载历史记录失败:', error);
    }
  },

  // 加载热门帖子
  async loadHotPosts() {
    try {
      // 模拟数据
      const mockPosts = [
        {
          id: 1,
          title: '小白鞋清洗小妙招，轻松去除顽固污渍',
          content: '分享一个清洗小白鞋的好方法，只需要牙膏、小苏打和牙刷，就能轻松去除各种污渍...',
          category: '经验',
          author: {
            nickname: '洗护达人',
            avatar: '/assets/images/avatar1.jpg'
          },
          images: ['/assets/images/post1.jpg'],
          likeCount: 128,
          commentCount: 32,
          createTime: '2小时前'
        },
        {
          id: 2,
          title: '新买的AJ1怎么保养？求建议',
          content: '刚入手了一双AJ1，想问问大家平时都是怎么保养的？有什么注意事项吗？',
          category: '问答',
          author: {
            nickname: '鞋控小王',
            avatar: '/assets/images/avatar2.jpg'
          },
          images: ['/assets/images/post2.jpg', '/assets/images/post3.jpg'],
          likeCount: 86,
          commentCount: 45,
          createTime: '5小时前'
        }
      ];

      // 实际API调用
      // const result = await getPosts({ page: 1, size: 2, sort: 'hot' });
      // this.setData({ hotPosts: result.list || [] });
      
      this.setData({ hotPosts: mockPosts });
    } catch (error) {
      console.error('加载社区内容失败:', error);
    }
  },

  // 跳转到上传页面
  goToUpload() {
    wx.switchTab({
      url: '/pages/upload/upload'
    });
  },

  // 跳转到洗护建议页面
  goToAdvice() {
    wx.navigateTo({
      url: '/pages/advice/advice'
    });
  },

  // 跳转到社区页面
  goToCommunity() {
    wx.switchTab({
      url: '/pages/community/community'
    });
  },

  // 跳转到附近店铺页面
  goToNearbyShops() {
    wx.navigateTo({
      url: '/pages/nearby-shops/nearby-shops'
    });
  },

  // 跳转到历史记录页面
  goToHistory() {
    wx.navigateTo({
      url: '/pages/history/history'
    });
  },

  // 查看识别结果
  viewResult(e) {
    const { id } = e.currentTarget.dataset;
    wx.navigateTo({
      url: `/pages/result/result?taskId=${id}`
    });
  },

  // 查看帖子详情
  viewPost(e) {
    const { id } = e.currentTarget.dataset;
    wx.navigateTo({
      url: `/pages/post-detail/post-detail?id=${id}`
    });
  },

  // 分享功能
  onShareAppMessage() {
    return {
      title: '智能鞋类识别 - AI驱动的鞋类洗护专家',
      desc: '拍照识别鞋类类型、材质和脏污程度，获取专业洗护建议',
      path: '/pages/index/index',
      imageUrl: '/assets/images/share-cover.jpg'
    };
  },

  onShareTimeline() {
    return {
      title: '智能鞋类识别 - AI驱动的鞋类洗护专家',
      query: '',
      imageUrl: '/assets/images/share-cover.jpg'
    };
  }
});
