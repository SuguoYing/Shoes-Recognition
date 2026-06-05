# plot_training_results.py - 无字体依赖
import matplotlib
matplotlib.use('Agg')  # 无界面模式，避免字体错误
import matplotlib.pyplot as plt
import csv
from pathlib import Path
import numpy as np

# 设置中文字体（如果系统有）或降级使用英文
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans', 'Arial Unicode MS', 'sans-serif']
plt.rcParams['axes.unicode_minus'] = False

def plot_from_csv(results_csv, save_dir):
    """从CSV绘制训练曲线"""
    if not Path(results_csv).exists():
        print(f'找不到: {results_csv}')
        return
    
    # 读取数据
    epochs = []
    train_box = []
    train_cls = []
    val_box = []
    val_cls = []
    map50 = []
    map5095 = []
    lr = []
    
    with open(results_csv, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            epochs.append(int(row['epoch']))
            train_box.append(float(row['train/box_loss']))
            train_cls.append(float(row['train/cls_loss']))
            val_box.append(float(row['val/box_loss']))
            val_cls.append(float(row['val/cls_loss']))
            map50.append(float(row['metrics/mAP50(B)']))
            map5095.append(float(row['metrics/mAP50-95(B)']))
            lr.append(float(row['lr/pg0']))
    
    # 创建图表
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('YOLO11n Brand10 Training Results (150 Epochs)', fontsize=16)
    
    # 1. 边界框损失
    axes[0, 0].plot(epochs, train_box, 'b-', label='Train Box Loss', linewidth=2)
    axes[0, 0].plot(epochs, val_box, 'r-', label='Val Box Loss', linewidth=2)
    axes[0, 0].set_xlabel('Epoch')
    axes[0, 0].set_ylabel('Box Loss')
    axes[0, 0].set_title('Box Loss Curve')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    
    # 2. 分类损失
    axes[0, 1].plot(epochs, train_cls, 'b-', label='Train Cls Loss', linewidth=2)
    axes[0, 1].plot(epochs, val_cls, 'r-', label='Val Cls Loss', linewidth=2)
    axes[0, 1].set_xlabel('Epoch')
    axes[0, 1].set_ylabel('Cls Loss')
    axes[0, 1].set_title('Classification Loss (10 Brands)')
    axes[0, 1].legend()
    axes[0, 1].grid(True, alpha=0.3)
    
    # 3. mAP曲线
    axes[1, 0].plot(epochs, map50, 'g-', label='mAP50', linewidth=2)
    axes[1, 0].plot(epochs, map5095, 'orange', label='mAP50-95', linewidth=2)
    axes[1, 0].axhline(y=0.8722, color='g', linestyle='--', alpha=0.5, label='Final mAP50: 0.872')
    axes[1, 0].set_xlabel('Epoch')
    axes[1, 0].set_ylabel('mAP')
    axes[1, 0].set_title('Mean Average Precision')
    axes[1, 0].legend()
    axes[1, 0].grid(True, alpha=0.3)
    axes[1, 0].set_ylim([0, 1])
    
    # 4. 学习率
    axes[1, 1].plot(epochs, lr, 'purple', linewidth=2)
    axes[1, 1].set_xlabel('Epoch')
    axes[1, 1].set_ylabel('Learning Rate')
    axes[1, 1].set_title('Learning Rate Schedule (Cosine)')
    axes[1, 1].set_yscale('log')
    axes[1, 1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    # 保存
    output = Path(save_dir) / 'training_curves.png'
    plt.savefig(output, dpi=300, bbox_inches='tight')
    print(f'✅ 训练曲线已保存: {output}')
    
    # 打印关键数据
    print(f'\n训练统计:')
    print(f'  总轮数: {len(epochs)}')
    print(f'  初始mAP50: {map50[0]:.4f}')
    print(f'  最终mAP50: {map50[-1]:.4f}')
    print(f'  最佳mAP50: {max(map50):.4f} (Epoch {epochs[map50.index(max(map50))]})')
    print(f'  训练时间: ~1.4 hours')

def plot_brand_comparison(save_dir):
    """绘制10品牌性能对比柱状图"""
    brands = ['adidas', 'anta', 'anta_0_00065', 'erke', 'kappa', 
              'lining', 'nb', 'nike', 'puma', 'xtep']
    ap50 = [0.913, 0.913, 0.899, 0.929, 0.834, 0.878, 0.904, 0.754, 0.928, 0.770]
    ap5095 = [0.428, 0.511, 0.494, 0.438, 0.384, 0.388, 0.476, 0.350, 0.434, 0.446]
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    
    # AP50对比
    colors = plt.cm.viridis(np.linspace(0, 1, len(brands)))
    bars1 = ax1.barh(brands, ap50, color=colors)
    ax1.set_xlim([0, 1])
    ax1.set_xlabel('AP50')
    ax1.set_title('AP50 by Brand (IoU=0.5)')
    ax1.axvline(x=0.872, color='r', linestyle='--', label='Average: 0.872')
    
    # 添加数值标签
    for i, (bar, val) in enumerate(zip(bars1, ap50)):
        ax1.text(val + 0.02, i, f'{val:.3f}', va='center', fontsize=9)
    
    ax1.legend()
    ax1.grid(True, alpha=0.3, axis='x')
    
    # AP50-95对比
    bars2 = ax2.barh(brands, ap5095, color=colors)
    ax2.set_xlim([0, 0.6])
    ax2.set_xlabel('AP50-95')
    ax2.set_title('AP50-95 by Brand (COCO Standard)')
    ax2.axvline(x=0.435, color='r', linestyle='--', label='Average: 0.435')
    
    for i, (bar, val) in enumerate(zip(bars2, ap5095)):
        ax2.text(val + 0.01, i, f'{val:.3f}', va='center', fontsize=9)
    
    ax2.legend()
    ax2.grid(True, alpha=0.3, axis='x')
    
    plt.tight_layout()
    output = Path(save_dir) / 'brand_comparison.png'
    plt.savefig(output, dpi=300, bbox_inches='tight')
    print(f'✅ 品牌对比图已保存: {output}')

if __name__ == '__main__':
    # 训练结果目录
    train_dir = Path(r'd:\QQFiles\ShoesRecognition\shoes-train\shoes-brand-train-yolo\runs\detect')
    results_csv = train_dir / 'results.csv'
    
    # 绘制
    plot_from_csv(results_csv, train_dir)
    plot_brand_comparison(train_dir)
    
    print('\n所有图表已生成完毕！')