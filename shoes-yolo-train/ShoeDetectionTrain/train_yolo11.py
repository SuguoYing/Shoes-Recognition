import os
import sys
import io
import logging
import time
import platform
from datetime import datetime, timedelta
from pathlib import Path
import torch
import psutil

# Windows编码修复
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='ignore')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='ignore')

# 离线模式
os.environ['ULTRALYTICS_OFFLINE'] = 'True'
os.environ['WANDB_DISABLED'] = 'True'

# 伪造字体和缓存（避免下载）
def setup_offline_cache():
    cache_root = Path.home() / '.cache' / 'ultralytics'
    cache_root.mkdir(parents=True, exist_ok=True)
    
    # AMP缓存
    amp_file = cache_root / 'amp_cache.pt'
    if not amp_file.exists():
        torch.save({'amp': True, 'device': 'cuda'}, amp_file)
    
    # 字体占位
    font_dir = Path.home() / 'AppData' / 'Roaming' / 'Ultralytics'
    font_dir.mkdir(parents=True, exist_ok=True)
    for font in ['Arial.ttf', 'Arial.Unicode.ttf']:
        (font_dir / font).touch(exist_ok=True)

setup_offline_cache()

from ultralytics import YOLO

# 日志配置
log_file = f"train_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(log_file, encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

def log_hardware():
    logger.info('=' * 60)
    logger.info('硬件检测')
    logger.info(f'CPU: {platform.processor()}')
    logger.info(f'核心: {psutil.cpu_count(logical=True)}逻辑核')
    mem = psutil.virtual_memory()
    logger.info(f'内存: {mem.total/(1024**3):.1f}GB (可用{mem.available/(1024**3):.1f}GB)')
    
    if torch.cuda.is_available():
        props = torch.cuda.get_device_properties(0)
        logger.info(f'GPU: {props.name} ({props.total_memory/(1024**3):.1f}GB)')
        logger.info(f'CUDA: {torch.version.cuda}')
    logger.info('=' * 60)

def on_train_epoch(trainer):
    epoch = trainer.epoch
    total = trainer.epochs
    if epoch % 10 == 0:
        logger.info(f'Progress: Epoch {epoch}/{total} ({epoch/total*100:.1f}%)')
        if torch.cuda.is_available():
            alloc = torch.cuda.memory_allocated() / (1024**3)
            logger.info(f'  GPU内存: {alloc:.2f}GB')

def main():
    log_hardware()
    
    data_path = r'd:\QQFiles\ShoeDetectionTrain\shoe-walking.v1i.yolov11\data.yaml'
    if not os.path.exists(data_path):
        logger.error(f'[ERROR] 数据集不存在: {data_path}')
        return
    logger.info(f'[OK] 数据集: {data_path}')
    
    # 检查旧目录，避免exist_ok=False报错
    save_dir = Path('runs/detect/shoe_detection_final')
    if save_dir.exists():
        logger.warning(f'[WARNING] 目录已存在: {save_dir}')
        logger.warning('删除旧目录或更换name参数')
        return
    
    if not Path('yolo11n.pt').exists():
        logger.error('[ERROR] 未找到 yolo11n.pt')
        return
    
    logger.info('加载模型...')
    model = YOLO('yolo11n.pt')
    logger.info('[OK] 模型加载成功')

    # 计算最大batch size (RTX 5060 8GB)
    # 目标显存占用: 6-7GB (留1-2GB余量)
    # 估算: 640x640图像, yolo11n每张约0.8-1GB显存
    max_batch = 16  # 尝试最大batch
    logger.info(f'尝试Batch: {max_batch} (目标显存占用: 6-7GB)')

    # 🔴 关键配置：workers=0 避免Windows多进程崩溃
    logger.info('-' * 60)
    logger.info('训练配置 (高性能模式):')
    logger.info(f'  Workers: 0 (禁用多进程)')
    logger.info(f'  Batch: {max_batch} (最大化GPU利用率)')
    logger.info('  Image Size: 640')
    logger.info('  AMP: True (RTX 5060)')
    logger.info('  Cache: True (启用内存缓存加速)')
    logger.info('-' * 60)

    model.add_callback('on_train_epoch_end', on_train_epoch)

    try:
        results = model.train(
            data=data_path,
            epochs=100,
            imgsz=640,
            batch=max_batch,        # 🔴 增大batch提升GPU利用率
            device=0,
            workers=0,              # 🔴 Windows必须设为0！
            patience=20,
            save=True,
            project='runs/detect',
            name='shoe_detection_final',
            exist_ok=False,
            pretrained=True,
            optimizer='AdamW',
            verbose=True,
            seed=0,
            deterministic=True,
            amp=True,
            cos_lr=True,
            close_mosaic=10,
            lr0=0.001,
            lrf=0.01,
            warmup_epochs=3,
            box=7.5,
            cls=0.5,
            dfl=1.5,
            dropout=0.0,
            val=True,
            plots=False,            # 🔴 禁用绘图，避免字体错误
            mosaic=0.5,
            cache=True,             # 🔴 启用内存缓存加速数据加载
        )
        
        logger.info('[OK] 训练完成!')
        metrics = model.val()
        logger.info(f'mAP50-95: {metrics.box.map:.4f}, mAP50: {metrics.box.map50:.4f}')
        
    except Exception as e:
        logger.error(f'[ERROR] {e}')
        raise

if __name__ == '__main__':
    main()