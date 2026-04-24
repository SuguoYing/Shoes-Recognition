// 社区页面逻辑
import { getPosts, likePost } from '../../api/community';
import { requireLogin } from '../../utils/auth';

Page({
  data: {
    // 当前分类
    currentCategory: 'all',
    // 分类列表
    categories: [
      { id: 'all', name: '全部' },
      { id: 'experience', name: '经验分享' },
      { id: 'question', name: '问答' },
      { id: 'showcase', name: '晒单' }
    ],
    // 帖子列表
    posts: [],
    // 分页参数
    page: 1,
    size: 10,
    // 加载状态
    loading: false,
    noMore: false
  },

  onLoad() {
    this.loadPosts();
  },

  onPullDownRefresh() {
    this.setData({ page: 1, noMore: false });
    this.loadPosts().finally(() => {
      wx.stopPullDownRefresh();
    });
  },

  onReachBottom() {
    if (!this.data.noMore && !this.data.loading) {
      this.loadMore();
    }
  },

  // 切换分类
  switchCategory(e) {
    const { id } = e.currentTarget.dataset;
    this.setData({
      currentCategory: id,
      page: 1,
      posts: [],
      noMore: false
    });
    this.loadPosts();
  },

  // 加载帖子列表
  async loadPosts() {
    this.setData({ loading: true });

    try {
      // 模拟数据
      const mockPosts = [
        {
          id: 1,
          title: '小白鞋清洗小妙招，轻松去除顽固污渍',
          content: '分享一个清洗小白鞋的好方法，只需要牙膏、小苏打和牙刷，就能轻松去除各种污渍...',
          category: '经验分享',
          author: {
            nickname: '洗护达人',
            avatar: '/assets/images/avatar1.jpg'
          },
          images: ['/assets/images/post1.jpg'],
          likeCount: 128,
          commentCount: 32,
          isLiked: false,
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
          isLiked: true,
          createTime: '5小时前'
        },
        {
          id: 3,
          title: '洗鞋店vs自己洗，哪个更划算？',
          content: '对比了一下洗鞋店和自己在家的洗护成本，给大家做个参考...',
          category: '经验分享',
          author: {
            nickname: '省钱小能手',
            avatar: '/assets/images/avatar3.jpg'
          },
          images: [],
          likeCount: 256,
          commentCount: 89,
          isLiked: false,
          createTime: '1天前'
        }
      ];

      // 实际API调用
      // const result = await getPosts({
      //   page: this.data.page,
      //   size: this.data.size,
      //   category: this.data.currentCategory
      // });

      setTimeout(() => {
        this.setData({
          posts: mockPosts,
          loading: false
        });
      }, 500);

    } catch (error) {
      this.setData({ loading: false });
      wx.showToast({
        title: '加载失败',
        icon: 'none'
      });
    }
  },

  // 加载更多
  async loadMore() {
    if (this.data.loading) return;

    this.setData({
      page: this.data.page + 1,
      loading: true
    });

    try {
      // 模拟加载更多
      setTimeout(() => {
        this.setData({
          noMore: true,
          loading: false
        });
      }, 500);
    } catch (error) {
      this.setData({ loading: false });
    }
  },

  // 查看帖子详情
  viewPost(e) {
    const { id } = e.currentTarget.dataset;
    wx.navigateTo({
      url: `/pages/post-detail/post-detail?id=${id}`
    });
  },

  // 点赞帖子
  likePost(e) {
    if (!requireLogin()) return;

    const { id } = e.currentTarget.dataset;
    const posts = this.data.posts.map(post => {
      if (post.id === id) {
        return {
          ...post,
          isLiked: !post.isLiked,
          likeCount: post.isLiked ? post.likeCount - 1 : post.likeCount + 1
        };
      }
      return post;
    });

    this.setData({ posts });

    // 实际API调用
    // likePost(id);
  },

  // 分享帖子
  sharePost(e) {
    const { id } = e.currentTarget.dataset;
    // 实现分享功能
  },

  // 发布帖子
  createPost() {
    if (!requireLogin()) return;

    wx.navigateTo({
      url: '/pages/create-post/create-post'
    });
  },

  // 分享功能
  onShareAppMessage() {
    return {
      title: '智能鞋类识别社区',
      path: '/pages/community/community'
    };
  }
});
