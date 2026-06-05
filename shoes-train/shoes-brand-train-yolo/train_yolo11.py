import os
import sys
import io
import logging
import time
import platform
import yaml
import torch
import psutil
from datetime import datetime, timedelta
from pathlib import Path

# Windows编码修复
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='ignore')

log_file = f"brand10_640_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(log_file, encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

os.environ['ULTRALYTICS_OFFLINE'] = 'True'
os.environ['WANDB_DISABLED'] = 'True'

from ultralytics import YOLO

def log_hardware():
    logger.info('=' * 70)
    logger.info('硬件检测 (16GB + RTX 5060 8GB)')
    logger.info('=' * 70)
    
    mem = psutil.virtual_memory()
    logger.info(f'内存: {mem.total/(1024**3):.1f}GB')
    
    if torch.cuda.is_available():
        props = torch.cuda.get_device_properties(0)
        logger.info(f'GPU: {props.name} ({props.total_memory/(1024**3):.1f}GB)')
        return 'cuda'
    return 'cpu'

def train_640(model_path, model_name, data_yaml, device, epochs=150):
    logger.info(f'\n{"="*70}')
    logger.info(f'训练 {model_name} - imgsz=640 (内存优化版)')
    logger.info(f'{"="*70}')
    
    if not os.path.exists(model_path):
        logger.error(f'模型不存在: {model_path}')
        return None, None
    
    model = YOLO(model_path)
    
    # 🔴 核心修改: imgsz=640 (内存减半)
    # 640x640 比 800x800 内存占用少约 36%，可以恢复部分增强
    config = {
        'data': data_yaml,
        'epochs': epochs,
        'imgsz': 640,           # 🔴 改为640（原800）
        'batch': 8,             # 保持8（显存够）
        'device': device,
        
        # 🔴 640分辨率下可以适当恢复workers（内存压力小了）
        'workers': 2,           # 🔴 从0改为2（平衡速度和稳定性）
        
        # 🔴 640下可以恢复mixup（内存够用了）
        'mixup': 0.1,           # 🔴 恢复为0.1（原0.0）
        'copy_paste': 0.0,      # 保持关闭
        
        'degrees': 20,
        'translate': 0.15,
        'scale': 0.6,
        'shear': 3,
        'perspective': 0.002,
        'flipud': 0.0,
        'fliplr': 0.5,
        'mosaic': 1.0,
        
        'patience': 30,
        'save': True,
        'project': 'runs/brand10_640',
        'name': f'{model_name}_640',
        'exist_ok': True,
        'pretrained': True,
        'optimizer': 'AdamW',
        'verbose': True,
        'seed': 42,
        
        'lr0': 0.002,
        'lrf': 0.01,
        'warmup_epochs': 5,
        
        'box': 7.5,
        'cls': 2.0,             # 10类分类权重
        'dfl': 1.5,
        'dropout': 0.1,
        
        'val': True,
        'plots': False,
        'cos_lr': True,
        'close_mosaic': 15,
        'amp': True,
        'cache': False,
    }
    
    logger.info('配置 (imgsz=640):')
    logger.info(f'  分辨率: {config["imgsz"]} (原800，内存省36%)')
    logger.info(f'  Workers: {config["workers"]} (从0改为2，提速)')
    logger.info(f'  Mixup: {config["mixup"]} (恢复0.1)')
    logger.info(f'  Batch: {config["batch"]}')
    
    start_time = time.time()
    
    try:
        results = model.train(**config)
        
        train_time = time.time() - start_time
        logger.info(f'[OK] 完成! 耗时: {timedelta(seconds=int(train_time))}')
        
        # 评估
        metrics = model.val(plots=False)
        
        logger.info(f'\n{"="*70}')
        logger.info('10品牌性能')
        brand_names = ['adidas', 'anta', 'anta_0_00065', 'erke', 'kappa', 
                      'lining', 'nb', 'nike', 'puma', 'xtep']
        
        if hasattr(metrics.box, 'ap') and len(metrics.box.ap) >= 10:
            for i, name in enumerate(brand_names):
                ap50 = metrics.box.ap50[i] if hasattr(metrics.box, 'ap50') else 0
                ap = metrics.box.ap[i]
                logger.info(f'  [{i}] {name:15s}: AP50={ap50:.3f}, AP50-95={ap:.3f}')
        
        logger.info(f'\n总体: mAP50={metrics.box.map50:.4f}, mAP50-95={metrics.box.map:.4f}')
        
        return model, results
        
    except Exception as e:
        logger.error(f'[ERROR] {e}', exc_info=True)
        return None, None

def main():
    data_yaml = r'd:\QQFiles\ShoeBrandDetection\Shoe-brand-detection.v1i.yolov11\data.yaml'
    device = log_hardware()
    
    # 检查数据集
    with open(data_yaml, 'r', encoding='utf-8') as f:
        data = yaml.safe_load(f)
    logger.info(f'数据集: {len(data["names"])}个品牌')
    
    # 训练
    model_path = r'd:\QQFiles\ShoeBrandDetection\yolo11n.pt'
    if os.path.exists(model_path):
        train_640(model_path, 'yolo11n', data_yaml, device, epochs=150)
    
    logger.info(f'\n完成! 日志: {log_file}')

if __name__ == '__main__':
    main()