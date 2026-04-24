# plot_detection_results.py - 鞋子检测训练结果可视化 (美化版)
import matplotlib
matplotlib.use('Agg')  # 无界面模式，避免字体错误
import matplotlib.pyplot as plt
import csv
from pathlib import Path
import numpy as np

# 设置中文字体（如果系统有）或降级使用英文
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans', 'Arial Unicode MS', 'sans-serif']
plt.rcParams['axes.unicode_minus'] = False

# 定义美观的配色方案
COLORS = {
    'primary': '#2E86AB',      # 主蓝色
    'secondary': '#A23B72',    # 紫红色
    'accent': '#F18F01',       # 橙色
    'success': '#C73E1D',      # 红色
    'info': '#3B1F2B',         # 深紫色
    'train': '#3498db',        # 训练 - 亮蓝
    'val': '#e74c3c',          # 验证 - 红
    'map50': '#27ae60',        # mAP50 - 绿
    'map5095': '#f39c12',      # mAP50-95 - 橙
    'grid': '#ecf0f1',         # 网格 - 浅灰
    'bg': '#fafafa',           # 背景
}


def plot_training_curves(results_csv, save_dir):
    """从CSV绘制训练曲线 - 美化版"""
    if not Path(results_csv).exists():
        print(f'找不到: {results_csv}')
        return
    
    # 读取数据
    epochs = []
    train_box = []
    train_cls = []
    train_dfl = []
    val_box = []
    val_cls = []
    val_dfl = []
    map50 = []
    map5095 = []
    precision = []
    recall = []
    lr = []
    
    with open(results_csv, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            epochs.append(int(row['epoch']))
            train_box.append(float(row['train/box_loss']))
            train_cls.append(float(row['train/cls_loss']))
            train_dfl.append(float(row['train/dfl_loss']))
            val_box.append(float(row['val/box_loss']))
            val_cls.append(float(row['val/cls_loss']))
            val_dfl.append(float(row['val/dfl_loss']))
            map50.append(float(row['metrics/mAP50(B)']))
            map5095.append(float(row['metrics/mAP50-95(B)']))
            precision.append(float(row['metrics/precision(B)']))
            recall.append(float(row['metrics/recall(B)']))
            lr.append(float(row['lr/pg0']))
    
    # 创建图表 (2x2布局，更紧凑美观)
    fig, axes = plt.subplots(2, 2, figsize=(16, 12), facecolor=COLORS['bg'])
    fig.suptitle('YOLO11 Shoe Detection Training Results', 
                 fontsize=20, fontweight='bold', color=COLORS['info'], y=0.98)
    
    # 1. 损失曲线 (合并box, cls, dfl)
    ax1 = axes[0, 0]
    ax1.set_facecolor(COLORS['bg'])
    ax1.plot(epochs, train_box, color=COLORS['train'], linewidth=2.5, 
             label='Train Box Loss', marker='o', markersize=3, markevery=5, alpha=0.8)
    ax1.plot(epochs, val_box, color=COLORS['val'], linewidth=2.5, 
             label='Val Box Loss', marker='s', markersize=3, markevery=5, alpha=0.8)
    ax1.plot(epochs, train_cls, color=COLORS['primary'], linewidth=2, 
             label='Train Cls Loss', linestyle='--', alpha=0.6)
    ax1.plot(epochs, val_cls, color=COLORS['secondary'], linewidth=2, 
             label='Val Cls Loss', linestyle='--', alpha=0.6)
    ax1.set_xlabel('Epoch', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Loss Value', fontsize=12, fontweight='bold')
    ax1.set_title('Training & Validation Loss', fontsize=14, fontweight='bold', pad=10)
    ax1.legend(loc='upper right', framealpha=0.9, fontsize=9)
    ax1.grid(True, alpha=0.3, color=COLORS['grid'], linestyle='--')
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    
    # 2. mAP曲线 (美化)
    ax2 = axes[0, 1]
    ax2.set_facecolor(COLORS['bg'])
    ax2.fill_between(epochs, map50, alpha=0.3, color=COLORS['map50'])
    ax2.fill_between(epochs, map5095, alpha=0.3, color=COLORS['map5095'])
    ax2.plot(epochs, map50, color=COLORS['map50'], linewidth=3, 
             label=f'mAP50 (Final: {map50[-1]:.3f})', marker='o', markersize=4, markevery=5)
    ax2.plot(epochs, map5095, color=COLORS['map5095'], linewidth=3, 
             label=f'mAP50-95 (Final: {map5095[-1]:.3f})', marker='s', markersize=4, markevery=5)
    # 添加最佳mAP线
    best_map50_idx = map50.index(max(map50))
    ax2.axhline(y=max(map50), color=COLORS['map50'], linestyle=':', alpha=0.5, linewidth=1.5)
    ax2.axvline(x=epochs[best_map50_idx], color=COLORS['accent'], linestyle=':', alpha=0.5, linewidth=1.5)
    ax2.scatter([epochs[best_map50_idx]], [max(map50)], color=COLORS['accent'], s=100, zorder=5, 
                label=f'Best: {max(map50):.3f} @ Epoch {epochs[best_map50_idx]}')
    ax2.set_xlabel('Epoch', fontsize=12, fontweight='bold')
    ax2.set_ylabel('mAP Score', fontsize=12, fontweight='bold')
    ax2.set_title('Mean Average Precision', fontsize=14, fontweight='bold', pad=10)
    ax2.legend(loc='lower right', framealpha=0.9, fontsize=9)
    ax2.grid(True, alpha=0.3, color=COLORS['grid'], linestyle='--')
    ax2.set_ylim([0, 1])
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    
    # 3. 精确率和召回率 (合并显示)
    ax3 = axes[1, 0]
    ax3.set_facecolor(COLORS['bg'])
    ax3.plot(epochs, precision, color=COLORS['primary'], linewidth=2.5, 
             label=f'Precision (Final: {precision[-1]:.3f})', marker='o', markersize=3, markevery=5)
    ax3.plot(epochs, recall, color=COLORS['secondary'], linewidth=2.5, 
             label=f'Recall (Final: {recall[-1]:.3f})', marker='s', markersize=3, markevery=5)
    # 添加F1分数区域
    f1_scores = [2 * (p * r) / (p + r) if (p + r) > 0 else 0 for p, r in zip(precision, recall)]
    ax3.fill_between(epochs, f1_scores, alpha=0.2, color=COLORS['accent'], label=f'F1 Score (Final: {f1_scores[-1]:.3f})')
    ax3.plot(epochs, f1_scores, color=COLORS['accent'], linewidth=2, linestyle='--')
    ax3.set_xlabel('Epoch', fontsize=12, fontweight='bold')
    ax3.set_ylabel('Score', fontsize=12, fontweight='bold')
    ax3.set_title('Precision, Recall & F1 Score', fontsize=14, fontweight='bold', pad=10)
    ax3.legend(loc='lower right', framealpha=0.9, fontsize=9)
    ax3.grid(True, alpha=0.3, color=COLORS['grid'], linestyle='--')
    ax3.set_ylim([0, 1])
    ax3.spines['top'].set_visible(False)
    ax3.spines['right'].set_visible(False)
    
    # 4. 学习率曲线
    ax4 = axes[1, 1]
    ax4.set_facecolor(COLORS['bg'])
    ax4.plot(epochs, lr, color=COLORS['info'], linewidth=2.5)
    ax4.fill_between(epochs, lr, alpha=0.3, color=COLORS['info'])
    ax4.set_xlabel('Epoch', fontsize=12, fontweight='bold')
    ax4.set_ylabel('Learning Rate', fontsize=12, fontweight='bold')
    ax4.set_title('Learning Rate Schedule (Cosine Annealing)', fontsize=14, fontweight='bold', pad=10)
    ax4.set_yscale('log')
    ax4.grid(True, alpha=0.3, color=COLORS['grid'], linestyle='--')
    ax4.spines['top'].set_visible(False)
    ax4.spines['right'].set_visible(False)
    
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    
    # 保存
    output = Path(save_dir) / 'training_curves.png'
    plt.savefig(output, dpi=300, bbox_inches='tight', facecolor=COLORS['bg'])
    print(f'✅ 训练曲线已保存: {output}')
    
    # 打印关键数据
    print(f'\n📊 训练统计:')
    print(f'  总轮数: {len(epochs)}')
    print(f'  初始mAP50: {map50[0]:.4f}')
    print(f'  最终mAP50: {map50[-1]:.4f}')
    print(f'  最佳mAP50: {max(map50):.4f} (Epoch {epochs[map50.index(max(map50))]})')
    print(f'  最终mAP50-95: {map5095[-1]:.4f}')
    print(f'  最终Precision: {precision[-1]:.4f}')
    print(f'  最终Recall: {recall[-1]:.4f}')
    
    return {
        'epochs': len(epochs),
        'final_map50': map50[-1],
        'final_map5095': map5095[-1],
        'final_precision': precision[-1],
        'final_recall': recall[-1],
        'best_map50': max(map50),
        'best_epoch': epochs[map50.index(max(map50))]
    }


def plot_validation_metrics(val_dir, save_dir):
    """绘制验证集性能指标 - 美化版"""
    val_path = Path(val_dir)
    if not val_path.exists():
        print(f'验证目录不存在: {val_dir}')
        return
    
    # 检查是否存在PR曲线图
    pr_curve = val_path / 'BoxPR_curve.png'
    f1_curve = val_path / 'BoxF1_curve.png'
    conf_matrix = val_path / 'confusion_matrix_normalized.png'
    
    if pr_curve.exists():
        print(f'✅ 找到PR曲线: {pr_curve}')
    if f1_curve.exists():
        print(f'✅ 找到F1曲线: {f1_curve}')
    
    # 创建验证指标摘要图
    fig, axes = plt.subplots(2, 2, figsize=(16, 14), facecolor=COLORS['bg'])
    fig.suptitle('Shoe Detection Validation Results', 
                 fontsize=20, fontweight='bold', color=COLORS['info'], y=0.98)
    
    try:
        from PIL import Image
        
        # PR曲线
        ax1 = axes[0, 0]
        if pr_curve.exists():
            img = Image.open(pr_curve)
            ax1.imshow(img)
            ax1.set_title('Precision-Recall Curve', fontsize=14, fontweight='bold', pad=10)
        else:
            ax1.text(0.5, 0.5, 'PR Curve Not Found', ha='center', va='center', 
                    fontsize=14, color=COLORS['secondary'])
            ax1.set_title('Precision-Recall Curve', fontsize=14, fontweight='bold', pad=10)
        ax1.axis('off')
        ax1.set_facecolor(COLORS['bg'])
        
        # F1曲线
        ax2 = axes[0, 1]
        if f1_curve.exists():
            img = Image.open(f1_curve)
            ax2.imshow(img)
            ax2.set_title('F1-Confidence Curve', fontsize=14, fontweight='bold', pad=10)
        else:
            ax2.text(0.5, 0.5, 'F1 Curve Not Found', ha='center', va='center',
                    fontsize=14, color=COLORS['secondary'])
            ax2.set_title('F1-Confidence Curve', fontsize=14, fontweight='bold', pad=10)
        ax2.axis('off')
        ax2.set_facecolor(COLORS['bg'])
        
        # 混淆矩阵
        ax3 = axes[1, 0]
        if conf_matrix.exists():
            img = Image.open(conf_matrix)
            ax3.imshow(img)
            ax3.set_title('Normalized Confusion Matrix', fontsize=14, fontweight='bold', pad=10)
        else:
            ax3.text(0.5, 0.5, 'Confusion Matrix Not Found', ha='center', va='center',
                    fontsize=14, color=COLORS['secondary'])
            ax3.set_title('Normalized Confusion Matrix', fontsize=14, fontweight='bold', pad=10)
        ax3.axis('off')
        ax3.set_facecolor(COLORS['bg'])
        
        # 验证样本可视化
        ax4 = axes[1, 1]
        val_batch = val_path / 'val_batch0_pred.jpg'
        if val_batch.exists():
            img = Image.open(val_batch)
            ax4.imshow(img)
            ax4.set_title('Validation Predictions Sample', fontsize=14, fontweight='bold', pad=10)
        else:
            ax4.text(0.5, 0.5, 'Validation Sample Not Found', ha='center', va='center',
                    fontsize=14, color=COLORS['secondary'])
            ax4.set_title('Validation Predictions', fontsize=14, fontweight='bold', pad=10)
        ax4.axis('off')
        ax4.set_facecolor(COLORS['bg'])
        
    except ImportError:
        print('PIL未安装，跳过验证结果可视化')
        for ax in axes.flat:
            ax.text(0.5, 0.5, 'Install PIL to view validation images', 
                   ha='center', va='center', fontsize=14, color=COLORS['secondary'])
    
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    output = Path(save_dir) / 'validation_summary.png'
    plt.savefig(output, dpi=300, bbox_inches='tight', facecolor=COLORS['bg'])
    print(f'✅ 验证摘要已保存: {output}')


def generate_summary_report(results_csv, val_dir, save_dir, metrics=None):
    """生成训练总结报告 - 美化版"""
    report_lines = []
    report_lines.append("=" * 70)
    report_lines.append("🎯 YOLO11 鞋子检测模型训练报告")
    report_lines.append("=" * 70)
    report_lines.append("")
    
    # 使用传入的metrics或重新计算
    if metrics:
        report_lines.append("【🚀 训练结果】")
        report_lines.append(f"  训练轮数: {metrics['epochs']}")
        report_lines.append(f"  最终mAP50: {metrics['final_map50']:.4f}")
        report_lines.append(f"  最终mAP50-95: {metrics['final_map5095']:.4f}")
        report_lines.append(f"  最终精确率: {metrics['final_precision']:.4f}")
        report_lines.append(f"  最终召回率: {metrics['final_recall']:.4f}")
        report_lines.append(f"  最佳mAP50: {metrics['best_map50']:.4f} (第{metrics['best_epoch']}轮)")
        report_lines.append("")
    elif Path(results_csv).exists():
        with open(results_csv, 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            if rows:
                final = rows[-1]
                report_lines.append("【🚀 训练结果】")
                report_lines.append(f"  训练轮数: {final['epoch']}")
                report_lines.append(f"  最终mAP50: {float(final['metrics/mAP50(B)']):.4f}")
                report_lines.append(f"  最终mAP50-95: {float(final['metrics/mAP50-95(B)']):.4f}")
                report_lines.append(f"  最终精确率: {float(final['metrics/precision(B)']):.4f}")
                report_lines.append(f"  最终召回率: {float(final['metrics/recall(B)']):.4f}")
                report_lines.append(f"  训练时间: {float(final['time'])/60:.1f} 分钟")
                report_lines.append("")
                
                # 计算最佳性能
                map50_values = [float(r['metrics/mAP50(B)']) for r in rows]
                best_epoch = map50_values.index(max(map50_values)) + 1
                report_lines.append(f"【⭐ 最佳性能】")
                report_lines.append(f"  最佳mAP50: {max(map50_values):.4f} (第{best_epoch}轮)")
                report_lines.append("")
    
    # 模型信息
    report_lines.append("【⚙️ 模型配置】")
    report_lines.append("  模型架构: YOLO11n")
    report_lines.append("  输入尺寸: 640x640")
    report_lines.append("  类别数: 1 (shoe)")
    report_lines.append("  优化器: SGD with Momentum")
    report_lines.append("  学习率调度: Cosine Annealing")
    report_lines.append("")
    
    # 性能评估
    report_lines.append("【📈 性能评估】")
    report_lines.append("  mAP50 > 0.9: 优秀")
    report_lines.append("  mAP50 > 0.8: 良好")
    report_lines.append("  mAP50 > 0.7: 合格")
    report_lines.append("")
    
    # 保存报告
    report_text = '\n'.join(report_lines)
    report_path = Path(save_dir) / 'training_report.txt'
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report_text)
    print(f'✅ 训练报告已保存: {report_path}')
    print('\n' + report_text)


if __name__ == '__main__':
    # 训练结果目录
    train_dir = Path(r'D:\QQFiles\ShoesRecognition\shoes-yolo-train\ShoeDetectionTrain\runs\detect\runs\detect\shoe_detection_final2')
    val_dir = Path(r'D:\QQFiles\ShoesRecognition\shoes-yolo-train\ShoeDetectionTrain\runs\detect\runs\detect\final_validation')
    results_csv = train_dir / 'results.csv'
    
    # 输出目录
    output_dir = Path(r'D:\QQFiles\ShoesRecognition\shoes-yolo-train\ShoeDetectionTrain\training_visualizations')
    output_dir.mkdir(exist_ok=True)
    
    print("=" * 70)
    print("🎨 开始生成鞋子检测训练可视化图表...")
    print("=" * 70)
    print()
    
    metrics = None
    
    # 绘制训练曲线
    if results_csv.exists():
        metrics = plot_training_curves(results_csv, output_dir)
    else:
        print(f'❌ 找不到训练结果文件: {results_csv}')
    
    print()
    
    # 绘制验证结果
    if val_dir.exists():
        plot_validation_metrics(val_dir, output_dir)
    else:
        print(f'❌ 找不到验证目录: {val_dir}')
    
    print()
    
    # 生成总结报告
    if results_csv.exists():
        generate_summary_report(results_csv, val_dir, output_dir, metrics)
    
    print()
    print("=" * 70)
    print("✨ 所有图表已生成完毕！")
    print(f"📁 输出目录: {output_dir}")
    print("=" * 70)
