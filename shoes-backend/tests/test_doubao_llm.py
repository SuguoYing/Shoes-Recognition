#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试豆包大模型API生成洗涤方案
使用OpenAI SDK调用豆包API
"""

import os
import sys
import io
import base64
from pathlib import Path
from dotenv import load_dotenv

# 设置UTF-8编码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 加载环境变量
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path)

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from openai import OpenAI


def encode_image_to_base64(image_path: str, max_size: tuple = (1024, 1024), quality: int = 85) -> str:
    """将图片转换为base64编码，并进行压缩"""
    try:
        from PIL import Image

        # 打开图片
        with Image.open(image_path) as img:
            # 转换为RGB模式（如果是RGBA）
            if img.mode == 'RGBA':
                img = img.convert('RGB')

            # 如果图片太大，进行缩放
            if img.size[0] > max_size[0] or img.size[1] > max_size[1]:
                img.thumbnail(max_size, Image.Resampling.LANCZOS)

            # 保存到内存
            import io as io_module
            buffer = io_module.BytesIO()
            img.save(buffer, format='JPEG', quality=quality)
            buffer.seek(0)

            encoded = base64.b64encode(buffer.read()).decode('utf-8')
            print(f"   图片已压缩: {img.size[0]}x{img.size[1]}, Base64大小: {len(encoded)/1024:.1f}KB")
            return encoded
    except ImportError:
        print("   ⚠️ PIL未安装，使用原始图片（可能会很慢）")
        with open(image_path, "rb") as image_file:
            encoded = base64.b64encode(image_file.read()).decode('utf-8')
            print(f"   原始图片Base64大小: {len(encoded)/1024:.1f}KB")
            return encoded


def build_prompt_with_image(
    brand: str,
    brand_confidence: float,
    category: str,
    category_confidence: float,
    primary_color: str,
    colors: list,
    dirt_level: str,
    dirt_score: float,
    has_stains: bool,
    condition: str
) -> str:
    """构建包含图片信息的prompt"""
    colors_str = ", ".join([f"{c[0]}({c[1]*100:.0f}%)" for c in colors])

    prompt = f"""请根据以下鞋子信息和图片，生成专业的洗涤保养方案（Markdown格式）：

【鞋子信息】
- 品牌: {brand} (置信度: {brand_confidence:.1%})
- 类别: {category} (置信度: {category_confidence:.1%})
- 主要颜色: {primary_color}
- 颜色分布: {colors_str}
- 脏污程度: {dirt_level} (评分: {dirt_score:.1%})
- 是否有明显污渍: {'是' if has_stains else '否'}
- 整体状况: {condition}

【图片说明】
请参考图片中鞋子的实际脏污情况和材质特征，给出针对性的洗涤建议。

请按以下Markdown格式输出：

### 所需工具
- 工具1
- 工具2

### 洗涤步骤

#### 步骤1：xxx
具体操作说明...

#### 步骤2：xxx
具体操作说明...

### 注意事项
- 注意事项1
- 注意事项2

### 保养建议
- 保养建议1
- 保养建议2

请确保建议具体、实用、专业，并结合图片中的实际情况。"""

    return prompt


def test_doubao_llm():
    """测试豆包大模型API"""
    print("=" * 70)
    print("🤖 测试豆包大模型API - 生成洗涤方案")
    print("=" * 70)

    # 获取API配置
    api_key = os.getenv('OPENAI_API_KEY')
    base_url = os.getenv('OPENAI_BASE_URL', 'https://ark.cn-beijing.volces.com/api/v3')
    model = os.getenv('OPENAI_MODEL', 'doubao-seed-2-0-lite-260215')

    if not api_key:
        print("❌ 错误: 未找到 OPENAI_API_KEY 环境变量")
        print("   请检查 .env 文件配置")
        return

    print(f"\n📋 配置信息:")
    print(f"   API Key: {api_key[:10]}...{api_key[-4:]}")
    print(f"   Base URL: {base_url}")
    print(f"   Model: {model}")

    # 测试图片路径
    test_image_path = project_root / "uploads" / "37a2cb6a-ffd0-4e02-9bdb-7435a044aa29.jpg"

    if not test_image_path.exists():
        print(f"\n❌ 错误: 测试图片不存在: {test_image_path}")
        return

    print(f"\n🖼️  测试图片: {test_image_path}")

    # 模拟鞋子分析结果（实际应该从模型识别获取）
    mock_analysis = {
        "brand": "未知品牌",
        "brand_confidence": 0.0,
        "category": "运动鞋",
        "category_confidence": 0.95,
        "primary_color": "白黑配色",
        "colors": [("白色", 0.7), ("黑色", 0.2), ("灰色", 0.1)],
        "dirt_level": "中度脏污",
        "dirt_score": 0.45,
        "has_stains": True,
        "condition": "fair"
    }

    # 构建prompt
    prompt = build_prompt_with_image(**mock_analysis)

    print(f"\n📤 构建的Prompt:")
    print("-" * 70)
    print(prompt[:500] + "..." if len(prompt) > 500 else prompt)
    print("-" * 70)

    # 创建OpenAI客户端 - 使用120秒超时
    try:
        import httpx
        http_client = httpx.Client(
            timeout=120.0,
            follow_redirects=True
        )
        client = OpenAI(
            base_url=base_url,
            api_key=api_key,
            http_client=http_client
        )
        print(f"\n✅ OpenAI客户端创建成功 (超时: 120s)")
    except Exception as e:
        print(f"\n❌ 创建客户端失败: {e}")
        return

    # 调用API
    print(f"\n🚀 调用豆包API生成洗涤方案...")
    print("   这可能需要几秒钟...")

    try:
        # 使用responses API（支持图片输入）- 豆包官方格式
        print(f"\n📸 正在编码图片...")
        base64_image = encode_image_to_base64(str(test_image_path))
        image_size_kb = len(base64_image) * 3 / 4 / 1024  # base64编码后大小约为原图的4/3
        print(f"   图片Base64大小: {image_size_kb:.1f} KB")

        print(f"\n📤 发送请求到豆包API...")
        print(f"   模型: {model}")
        print(f"   超时设置: 60秒")

        import httpx

        # 创建带超时的HTTP客户端
        http_client = httpx.Client(timeout=60.0)
        client = OpenAI(
            base_url=base_url,
            api_key=api_key,
            http_client=http_client
        )

        response = client.responses.create(
            model=model,
            input=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_image",
                            "image_url": f"data:image/jpeg;base64,{base64_image}"
                        },
                        {
                            "type": "input_text",
                            "text": prompt
                        }
                    ]
                }
            ]
        )

        print(f"\n✅ API调用成功!")
        print(f"\n📊 响应信息:")
        print(f"   Response ID: {response.id}")
        print(f"   Model: {response.model}")
        print(f"   Status: {response.status}")

        # 解析响应内容
        content_text = ""
        if hasattr(response, 'output') and response.output:
            print(f"\n📝 生成的洗涤方案 (Markdown格式):")
            print("=" * 70)

            for item in response.output:
                if item.type == "message" and hasattr(item, 'content'):
                    for content in item.content:
                        if content.type == "output_text":
                            print(content.text)
                            content_text = content.text

            print("=" * 70)

        # 显示Token使用情况
        if hasattr(response, 'usage') and response.usage:
            print(f"\n📈 Token使用情况:")
            print(f"   Input tokens: {response.usage.input_tokens}")
            print(f"   Output tokens: {response.usage.output_tokens}")
            print(f"   Total tokens: {response.usage.total_tokens}")

        # 保存结果到文件
        output_dir = Path(__file__).parent / "output"
        output_dir.mkdir(exist_ok=True)
        output_file = output_dir / "llm_washing_plan.md"

        with open(output_file, "w", encoding="utf-8") as f:
            f.write(f"# 洗涤方案生成结果\n\n")
            f.write(f"**测试时间**: {response.created_at}\n")
            f.write(f"**模型**: {response.model}\n")
            f.write(f"**Response ID**: {response.id}\n\n")
            f.write(f"## 生成的洗涤方案\n\n")
            f.write(content_text)
            f.write(f"\n\n## Token使用\n\n")
            f.write(f"- Input tokens: {response.usage.input_tokens}\n")
            f.write(f"- Output tokens: {response.usage.output_tokens}\n")
            f.write(f"- Total tokens: {response.usage.total_tokens}\n")

        print(f"\n💾 结果已保存到: {output_file}")

    except Exception as e:
        print(f"\n❌ API调用失败: {e}")
        import traceback
        traceback.print_exc()


def test_simple_text():
    """简单文本测试（不带图片）"""
    print("\n" + "=" * 70)
    print("📝 简单文本测试（不带图片）")
    print("=" * 70)

    api_key = os.getenv('OPENAI_API_KEY')
    base_url = os.getenv('OPENAI_BASE_URL', 'https://ark.cn-beijing.volces.com/api/v3')
    model = os.getenv('OPENAI_MODEL', 'doubao-seed-2-0-lite-260215')

    client = OpenAI(
        base_url=base_url,
        api_key=api_key,
    )

    # 简单prompt
    simple_prompt = """请根据以下鞋子信息，生成专业的洗涤保养方案（Markdown格式）：

【鞋子信息】
- 品牌: Nike
- 类别: 运动鞋
- 主要颜色: 白色
- 脏污程度: 中度脏污
- 材质: 网面+合成革

请按以下格式输出：
### 所需工具
### 洗涤步骤
### 注意事项
### 保养建议"""

    try:
        response = client.responses.create(
            model=model,
            input=simple_prompt
        )

        print(f"\n✅ 简单文本测试成功!")
        print(f"\n📝 响应内容:")
        print("-" * 70)

        for item in response.output:
            if item.type == "message" and hasattr(item, 'content'):
                for content in item.content:
                    if content.type == "output_text":
                        print(content.text)

        print("-" * 70)

    except Exception as e:
        print(f"\n❌ 简单文本测试失败: {e}")


if __name__ == "__main__":
    # 先测试简单文本
    test_simple_text()

    # 再测试带图片的完整流程
    print("\n" + "=" * 70)
    test_doubao_llm()
