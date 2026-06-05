# check_results.py - 验证并生成图表
from ultralytics import YOLO

# 加载训练好的模型
model = YOLO(r'D:\QQFiles\ShoeDetectionTrain\runs\detect\runs\detect\shoe_detection_final2\weights\best.pt')

# 运行验证（自动生成PR曲线、混淆矩阵等）
metrics = model.val(
    data=r'd:\QQFiles\ShoeDetectionTrain\shoe-walking.v1i.yolov11\data.yaml',
    plots=True,  # 开启绘图
    save_json=True,
    project='runs/detect',
    name='final_validation'
)

print(f'mAP50-95: {metrics.box.map:.4f}')
print(f'图表已保存到: runs/detect/final_validation')