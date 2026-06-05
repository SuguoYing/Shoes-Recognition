"""
测试模块

包含所有测试脚本：
- test_shoe_analysis.py: 鞋子分析服务测试
- test_shoe_detection.py: 鞋子检测测试
- test_image_analysis.py: 图像分析测试
- test_openai.py: OpenAI 服务测试

使用方法:
    # 运行所有测试
    python -m pytest tests/
    
    # 运行单个测试
    python tests/test_shoe_analysis.py
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.absolute()
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))
