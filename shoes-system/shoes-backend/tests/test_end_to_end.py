#!/usr/bin/env python3
"""
端到端测试 - 完整检测流程

测试整个流程：
1. 图片上传
2. 鞋子检测 (YOLO)
3. 品牌识别 (YOLO)
4. 类别分类 (FastAI)
5. 颜色/脏污分析 (OpenCV)
6. LLM生成洗涤建议 (豆包API)

使用方法:
    cd shoes-backend
    python tests/test_end_to_end.py
"""

import os
import sys
import io
import asyncio
from pathlib import Path
from datetime import datetime

# 设置UTF-8编码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 添加项目路径
project_root = Path(__file__).parent.parent.absolute()
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv
load_dotenv(project_root / ".env")

import cv2
import numpy as np

# 导入服务
from app.services.shoe_analysis_service import (
    ShoeAnalysisService,
    get_shoe_analysis_service
)


class Colors:
    """终端颜色"""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


def print_header(text):
    print(f"\n{Colors.HEADER}{'='*70}{Colors.ENDC}")
    print(f"{Colors.HEADER}{text}{Colors.ENDC}")
    print(f"{Colors.HEADER}{'='*70}{Colors.ENDC}")


def print_step(step_num, text):
    print(f"\n{Colors.OKCYAN}[步骤 {step_num}] {text}{Colors.ENDC}")
    print("-" * 70)


def print_success(text):
    print(f"{Colors.OKGREEN}✅ {text}{Colors.ENDC}")


def print_warning(text):
    print(f"{Colors.WARNING}⚠️  {text}{Colors.ENDC}")


def print_error(text):
    print(f"{Colors.FAIL}❌ {text}{Colors.ENDC}")


def print_info(label, value):
    print(f"  {label}: {Colors.OKBLUE}{value}{Colors.ENDC}")


async def test_end_to_end():
    """测试完整端到端流程"""
    start_time = datetime.now()
    
    print_header("🧪 端到端检测流程测试")
    
    # 测试图片路径
    test_image_path = project_root / "uploads" / "37a2cb6a-ffd0-4e02-9bdb-7435a044aa29.jpg"
    
    print_info("测试图片", test_image_path)
    print_info("图片存在", test_image_path.exists())
    
    if not test_image_path.exists():
        print_error(f"测试图片不存在: {test_image_path}")
        return
    
    # 步骤1: 获取服务实例
    print_step(1, "初始化分析服务")
    try:
        service = get_shoe_analysis_service()
        print_success("分析服务初始化成功")
        print_info("检测模型", "已加载" if service.detection_model else "未加载")
        print_info("品牌模型", "已加载" if service.brand_model else "未加载")
        print_info("类别模型", "已加载" if service.category_model else "未加载")
    except Exception as e:
        print_error(f"服务初始化失败: {e}")
        return
    
    # 步骤2: 分析图片
    print_step(2, "执行完整图片分析")
    print("  这将执行以下分析:")
    print("    - YOLO鞋子检测")
    print("    - 品牌识别")
    print("    - 类别分类")
    print("    - 颜色分析")
    print("    - 脏污检测")
    print("  请稍候...")
    
    try:
        results = await service.analyze_image(
            str(test_image_path),
            confidence_threshold=0.5
        )
        
        if not results:
            print_warning("未检测到鞋子")
            return
        
        print_success(f"检测到 {len(results)} 只鞋子")
        
    except Exception as e:
        print_error(f"图片分析失败: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # 步骤3: 显示每只鞋子的分析结果
    print_step(3, "分析结果详情")
    
    for i, result in enumerate(results, 1):
        print(f"\n{Colors.BOLD}鞋子 #{i}{Colors.ENDC}")
        print("-" * 50)
        
        # 检测信息
        print(f"  📍 检测框:")
        bbox = result.detection.bbox
        print(f"     位置: ({bbox['x1']}, {bbox['y1']}) - ({bbox['x2']}, {bbox['y2']})")
        print(f"     尺寸: {bbox['width']} x {bbox['height']}")
        print(f"     置信度: {result.detection.confidence:.2%}")
        
        # 品牌识别
        print(f"  🏷️  品牌:")
        print(f"     识别结果: {result.brand.brand}")
        print(f"     置信度: {result.brand.confidence:.2%}")
        if result.brand.all_brands:
            print(f"     候选品牌:")
            for brand, conf in sorted(result.brand.all_brands.items(), 
                                      key=lambda x: x[1], reverse=True)[:3]:
                print(f"       - {brand}: {conf:.2%}")
        
        # 类别分类
        print(f"  👟 类别:")
        print(f"     识别结果: {result.category.category}")
        print(f"     置信度: {result.category.confidence:.2%}")
        if result.category.all_categories:
            top_cats = sorted(result.category.all_categories.items(), 
                             key=lambda x: x[1], reverse=True)[:3]
            print(f"     候选类别:")
            for cat, conf in top_cats:
                print(f"       - {cat}: {conf:.2%}")
        
        # 颜色分析
        print(f"  🎨 颜色:")
        print(f"     主色调: {result.colors.primary_color}")
        print(f"     颜色分布:")
        for color, ratio in result.colors.dominant_colors[:3]:
            print(f"       - {color}: {ratio:.1%}")
        
        # 脏污分析
        print(f"  🧼 脏污:")
        print(f"     脏污程度: {result.dirt.dirt_level}")
        print(f"     脏污评分: {result.dirt.dirt_score:.2%}")
        print(f"     是否有明显污渍: {'是' if result.dirt.has_stains else '否'}")
        
        # 整体状况
        print(f"  📊 整体状况: {result.condition}")
    
    # 步骤4: 生成洗涤建议
    print_step(4, "调用LLM生成洗涤建议")
    print("  使用豆包API生成专业洗涤方案...")
    print("  这可能需要一些时间（最多120秒）...")
    
    try:
        primary_result = results[0]  # 使用第一只鞋子的结果
        recommendations = await service.generate_recommendations(primary_result)
        
        print_success("洗涤建议生成成功")
        
        print(f"\n{Colors.BOLD}洗涤方案:{Colors.ENDC}")
        print("-" * 70)
        print(recommendations.get('washing', '无内容'))
        
        print(f"\n{Colors.BOLD}保养建议:{Colors.ENDC}")
        print("-" * 70)
        print(recommendations.get('care', '无内容'))
        
    except Exception as e:
        print_error(f"生成洗涤建议失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 步骤5: 保存结果
    print_step(5, "保存测试结果")
    
    output_dir = Path(__file__).parent / "output"
    output_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = output_dir / f"end_to_end_test_{timestamp}.md"
    
    try:
        with open(output_file, "w", encoding="utf-8") as f:
            f.write("# 端到端检测测试结果\n\n")
            f.write(f"**测试时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"**测试图片**: {test_image_path.name}\n\n")
            
            f.write("## 检测到的鞋子\n\n")
            for i, result in enumerate(results, 1):
                f.write(f"### 鞋子 #{i}\n\n")
                f.write(f"**检测信息**:\n")
                f.write(f"- 置信度: {result.detection.confidence:.2%}\n")
                f.write(f"- 检测框: ({result.detection.bbox['x1']}, {result.detection.bbox['y1']}) - ")
                f.write(f"({result.detection.bbox['x2']}, {result.detection.bbox['y2']})\n\n")
                
                f.write(f"**品牌识别**:\n")
                f.write(f"- 结果: {result.brand.brand}\n")
                f.write(f"- 置信度: {result.brand.confidence:.2%}\n\n")
                
                f.write(f"**类别分类**:\n")
                f.write(f"- 结果: {result.category.category}\n")
                f.write(f"- 置信度: {result.category.confidence:.2%}\n\n")
                
                f.write(f"**颜色分析**:\n")
                f.write(f"- 主色调: {result.colors.primary_color}\n")
                f.write(f"- 颜色分布: {result.colors.dominant_colors}\n\n")
                
                f.write(f"**脏污分析**:\n")
                f.write(f"- 程度: {result.dirt.dirt_level}\n")
                f.write(f"- 评分: {result.dirt.dirt_score:.2%}\n")
                f.write(f"- 有污渍: {'是' if result.dirt.has_stains else '否'}\n\n")
            
            if 'recommendations' in locals():
                f.write("## LLM生成的洗涤方案\n\n")
                f.write(recommendations.get('washing', ''))
                f.write("\n\n## 保养建议\n\n")
                f.write(recommendations.get('care', ''))
        
        print_success(f"结果已保存: {output_file}")
        
    except Exception as e:
        print_error(f"保存结果失败: {e}")
    
    # 测试总结
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    print_header("📊 测试总结")
    print_info("检测到的鞋子数量", len(results))
    print_info("总耗时", f"{duration:.1f} 秒")
    print_info("平均每只鞋子耗时", f"{duration/len(results):.1f} 秒" if results else "N/A")
    
    if results:
        primary = results[0]
        print_info("主要检测结果", "")
        print(f"    品牌: {primary.brand.brand} ({primary.brand.confidence:.1%})")
        print(f"    类别: {primary.category.category} ({primary.category.confidence:.1%})")
        print(f"    颜色: {primary.colors.primary_color}")
        print(f"    脏污: {primary.dirt.dirt_level} ({primary.dirt.dirt_score:.1%})")
    
    print_success("端到端测试完成!")


async def test_individual_components():
    """测试各个组件单独工作是否正常"""
    print_header("🔧 组件单独测试")
    
    test_image_path = project_root / "uploads" / "37a2cb6a-ffd0-4e02-9bdb-7435a044aa29.jpg"
    
    # 测试1: 图片加载
    print_step(1, "测试图片加载")
    try:
        image = cv2.imread(str(test_image_path))
        if image is not None:
            print_success(f"图片加载成功: {image.shape[1]}x{image.shape[0]}")
        else:
            print_error("图片加载失败")
            return False
    except Exception as e:
        print_error(f"图片加载异常: {e}")
        return False
    
    # 测试2: 服务初始化
    print_step(2, "测试服务初始化")
    try:
        service = get_shoe_analysis_service()
        print_success("服务初始化成功")
    except Exception as e:
        print_error(f"服务初始化失败: {e}")
        return False
    
    # 测试3: 模型加载状态
    print_step(3, "检查模型加载状态")
    models_status = {
        "检测模型": service.detection_model is not None,
        "品牌模型": service.brand_model is not None,
        "类别模型": service.category_model is not None,
    }
    
    all_loaded = all(models_status.values())
    for name, loaded in models_status.items():
        if loaded:
            print_success(f"{name}: 已加载")
        else:
            print_warning(f"{name}: 未加载")
    
    # 测试4: 图片压缩
    print_step(4, "测试图片压缩")
    try:
        base64_str = service._encode_image_to_base64(image)
        print_success(f"图片压缩成功: {len(base64_str)/1024:.1f} KB")
    except Exception as e:
        print_error(f"图片压缩失败: {e}")
        return False
    
    # 测试5: 环境变量
    print_step(5, "检查环境变量")
    env_vars = [
        "OPENAI_API_KEY",
        "OPENAI_BASE_URL",
        "OPENAI_MODEL"
    ]
    
    for var in env_vars:
        value = os.getenv(var)
        if value:
            masked = value[:10] + "..." + value[-4:] if len(value) > 20 else value
            print_success(f"{var}: {masked}")
        else:
            print_warning(f"{var}: 未设置")
    
    return all_loaded


if __name__ == "__main__":
    # 先测试各个组件
    print("\n" + "="*70)
    print("开始组件测试...")
    print("="*70)
    
    components_ok = asyncio.run(test_individual_components())
    
    if components_ok:
        print("\n" + "="*70)
        print("组件测试通过，开始端到端测试...")
        print("="*70)
        
        # 执行完整端到端测试
        asyncio.run(test_end_to_end())
    else:
        print("\n" + "="*70)
        print_warning("部分组件未加载，但仍尝试端到端测试...")
        print("="*70)
        asyncio.run(test_end_to_end())
