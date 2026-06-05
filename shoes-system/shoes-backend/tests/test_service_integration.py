#!/usr/bin/env python3
"""
测试修改后的 shoe_analysis_service 集成
验证LLM调用和图片压缩功能
"""

import os
import sys
import io
import asyncio
from pathlib import Path

# 设置UTF-8编码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 添加项目路径
project_root = Path(__file__).parent.parent.absolute()
sys.path.insert(0, str(project_root))

import cv2
import numpy as np
from dotenv import load_dotenv

# 加载环境变量
load_dotenv(project_root / ".env")

from app.services.shoe_analysis_service import (
    ShoeAnalysisService, 
    ShoeDetection, 
    BrandDetection, 
    CategoryDetection,
    ColorAnalysis,
    DirtAnalysis,
    ShoeAnalysisResult
)


async def test_llm_with_image():
    """测试带图片的LLM调用"""
    print("=" * 70)
    print("测试 LLM 生成洗涤方案（带图片）")
    print("=" * 70)
    
    # 创建服务实例
    service = ShoeAnalysisService()
    
    # 加载测试图片
    image_path = project_root / "uploads" / "37a2cb6a-ffd0-4e02-9bdb-7435a044aa29.jpg"
    
    if not image_path.exists():
        print(f"❌ 测试图片不存在: {image_path}")
        return
    
    print(f"\n📸 加载测试图片: {image_path}")
    image = cv2.imread(str(image_path))
    print(f"   图片尺寸: {image.shape[1]} x {image.shape[0]}")
    
    # 创建模拟的ShoeAnalysisResult
    detection = ShoeDetection(
        bbox={'x1': 100, 'y1': 100, 'x2': 500, 'y2': 400, 'width': 400, 'height': 300},
        confidence=0.95,
        cropped_image=image  # 使用完整图片作为裁剪后的图片
    )
    
    brand = BrandDetection(
        brand="Nike",
        confidence=0.88,
        all_brands={"Nike": 0.88, "Adidas": 0.05}
    )
    
    category = CategoryDetection(
        category="运动鞋",
        confidence=0.95,
        all_categories={"运动鞋": 0.95, "休闲鞋": 0.03}
    )
    
    colors = ColorAnalysis(
        dominant_colors=[("白色", 0.7), ("黑色", 0.2), ("灰色", 0.1)],
        primary_color="白黑配色",
        color_palette=[(255, 255, 255), (0, 0, 0), (128, 128, 128)]
    )
    
    dirt = DirtAnalysis(
        dirt_level="moderate",
        dirt_score=0.45,
        dirt_areas=[{"area": "鞋头", "level": "medium"}],
        has_stains=True
    )
    
    analysis = ShoeAnalysisResult(
        detection=detection,
        brand=brand,
        category=category,
        colors=colors,
        dirt=dirt,
        condition="fair"
    )
    
    print("\n🤖 调用LLM生成建议...")
    print("   这可能需要一些时间（最多120秒）...")
    
    try:
        recommendations = await service.generate_recommendations(analysis)
        
        print("\n✅ LLM调用成功!")
        print("\n" + "=" * 70)
        print("生成的洗涤方案:")
        print("=" * 70)
        print(recommendations.get('washing', '无内容'))
        print("\n" + "=" * 70)
        print("保养建议:")
        print("=" * 70)
        print(recommendations.get('care', '无内容'))
        
        # 保存结果
        output_dir = Path(__file__).parent / "output"
        output_dir.mkdir(exist_ok=True)
        output_file = output_dir / "service_integration_test.md"
        
        with open(output_file, "w", encoding="utf-8") as f:
            f.write("# 服务集成测试结果\n\n")
            f.write("## 洗涤方案\n\n")
            f.write(recommendations.get('washing', ''))
            f.write("\n\n## 保养建议\n\n")
            f.write(recommendations.get('care', ''))
        
        print(f"\n💾 结果已保存: {output_file}")
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()


async def test_image_compression():
    """测试图片压缩功能"""
    print("\n" + "=" * 70)
    print("测试图片压缩功能")
    print("=" * 70)
    
    service = ShoeAnalysisService()
    
    # 加载大图片
    image_path = project_root / "uploads" / "37a2cb6a-ffd0-4e02-9bdb-7435a044aa29.jpg"
    image = cv2.imread(str(image_path))
    
    print(f"\n原始图片: {image.shape[1]} x {image.shape[0]}")
    print(f"原始大小: {image.nbytes / 1024:.1f} KB")
    
    # 测试压缩
    print("\n压缩图片...")
    base64_str = service._encode_image_to_base64(image)
    
    print(f"\n✅ 压缩完成!")
    print(f"Base64大小: {len(base64_str) / 1024:.1f} KB")


if __name__ == "__main__":
    # 测试图片压缩
    asyncio.run(test_image_compression())
    
    # 测试LLM调用
    print("\n")
    asyncio.run(test_llm_with_image())
