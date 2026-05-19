import io
import re
import json
import base64
import logging
from typing import Dict, Any, Optional

import numpy as np
import cv2
from PIL import Image

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from app.config import settings
from app.services.models import ShoeAnalysisResult

logger = logging.getLogger(__name__)


class LLMService:
    async def generate_recommendations(self, analysis: ShoeAnalysisResult) -> Dict[str, str]:
        prompt = build_prompt(analysis)

        try:
            if OPENAI_AVAILABLE and hasattr(settings, 'OPENAI_API_KEY') and settings.OPENAI_API_KEY:
                import httpx

                http_client = httpx.AsyncClient(
                    timeout=120.0,
                    follow_redirects=True
                )

                client = openai.AsyncOpenAI(
                    api_key=settings.OPENAI_API_KEY,
                    base_url=getattr(settings, 'OPENAI_BASE_URL', 'https://ark.cn-beijing.volces.com/api/v3'),
                    http_client=http_client
                )

                model = getattr(settings, 'OPENAI_MODEL', 'doubao-seed-2-0-lite-260215')

                content = []
                if analysis.detection.cropped_image is not None:
                    base64_image = encode_image_to_base64(analysis.detection.cropped_image)
                    content.append({
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    })
                content.append({
                    "type": "text",
                    "text": prompt
                })

                response = await client.chat.completions.create(
                    model=model,
                    messages=[
                        {
                            "role": "user",
                            "content": content
                        }
                    ]
                )

                content_text = response.choices[0].message.content

                llm_features = extract_llm_features(content_text)

                if llm_features:
                    apply_llm_features(analysis, llm_features)

                washing = ""
                care = ""
                other_sections = []

                if "###" in content_text:
                    sections = content_text.split("###")
                    for section in sections:
                        section = section.strip()
                        if not section:
                            continue

                        lines = section.split('\n', 1)
                        title = lines[0].strip() if lines else ""
                        section_content = "### " + section if not section.startswith("#") else "###" + section

                        if any(keyword in title for keyword in ["洗涤", "清洗", "所需工具", "步骤"]):
                            if washing:
                                washing += "\n\n" + section_content
                            else:
                                washing = section_content
                        elif any(keyword in title for keyword in ["保养", "维护", "存放", "防护"]):
                            if care:
                                care += "\n\n" + section_content
                            else:
                                care = section_content
                        elif any(keyword in title for keyword in ["注意", "禁止", "警告"]):
                            other_sections.append(section_content)

                if not washing and other_sections:
                    washing = "\n\n".join(other_sections)

                if not washing:
                    washing = content_text if content_text else "请使用温和的清洁剂和软毛刷进行清洗。"

                if not care:
                    care = """- 日常维护：每次穿着后，及时用干净软布擦去鞋面浮灰和浅层污渍
- 存放防护：长期不穿时，清理干净鞋子后塞入鞋撑维持鞋型，放置在干燥通风处
- 防污预处理：可以在鞋面喷一层专业的运动鞋防水防污喷雾
- 穿着防护：尽量避免在雨天穿着，防止雨水浸泡导致开胶发黄"""

                return {
                    'washing': washing.strip(),
                    'care': care.strip(),
                    'llm_features': llm_features
                }
            else:
                logger.warning("OpenAI API未配置，使用默认建议")
                return get_default_recommendations(analysis)

        except Exception as e:
            logger.error(f"大模型API调用错误: {e}")
            return get_default_recommendations(analysis)
        finally:
            if 'http_client' in locals():
                await http_client.aclose()


def build_prompt(analysis: ShoeAnalysisResult) -> str:
    colors_str = ", ".join([f"{c[0]}({c[1] * 100:.0f}%)" for c in analysis.colors.dominant_colors])

    dirt_level_map = {
        "clean": "干净",
        "light": "轻微脏污",
        "moderate": "中度脏污",
        "heavy": "重度脏污",
        "severe": "严重脏污"
    }
    dirt_level_cn = dirt_level_map.get(analysis.dirt.dirt_level, analysis.dirt.dirt_level)

    prompt = f"""你是一位专业的鞋子清洗保养专家。请根据提供的鞋子图片和系统识别的信息，重新分析并提取鞋子的特征，然后生成详细的洗涤保养方案。

【系统识别的参考信息（可能不完全准确）】
- 品牌: {analysis.brand.brand} (置信度: {analysis.brand.confidence:.1%})
- 类别: {analysis.category.category} (置信度: {analysis.category.confidence:.1%})
- 材质: {analysis.material.material} (置信度: {analysis.material.confidence:.1%})
- 主要颜色: {analysis.colors.primary_color}
- 颜色分布: {colors_str}
- 脏污程度: {dirt_level_cn} (评分: {analysis.dirt.dirt_score:.1%})
- 是否有明显污渍: {'是' if analysis.dirt.has_stains else '否'}

请基于图片重新分析，并在回复开头以JSON格式返回你的识别结果（覆盖系统识别）：

```json
{{
  "brand": "品牌名称",
  "category": "鞋子类型（如：运动鞋/皮鞋/帆布鞋等）",
  "material": "主要材质",
  "primary_color": "主要颜色",
  "secondary_colors": ["次要颜色1", "次要颜色2"],
  "dirt_level": "脏污程度（clean/light/moderate/heavy）",
  "has_stains": true/false,
  "confidence": 0.95
}}
```

然后继续输出洗涤保养方案（所有内容必须使用中文，脏污程度请使用中文描述如：干净/轻微脏污/中度脏污/重度脏污/严重脏污）：

### 洗涤步骤
详细描述清洗这双鞋子的具体步骤

### 所需工具
列出需要的清洁工具

### 注意事项
重要的清洗禁忌和注意事项

### 保养建议
日常保养和存放建议

请确保JSON格式正确，且洗涤方案基于你重新识别的材质和脏污程度。"""

    return prompt


def extract_llm_features(content_text: str) -> Optional[Dict[str, Any]]:
    try:
        json_match = re.search(r'```json\s*(.*?)\s*```', content_text, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
        else:
            json_match = re.search(r'\{[\s\S]*"brand"[\s\S]*\}', content_text)
            if json_match:
                json_str = json_match.group(0)
            else:
                return None

        features = json.loads(json_str)
        logger.info(f"LLM识别特征: {features}")
        return features
    except Exception as e:
        logger.warning(f"解析LLM特征失败: {e}")
        return None


def apply_llm_features(analysis: ShoeAnalysisResult, llm_features: Dict[str, Any]) -> None:
    try:
        if 'brand' in llm_features and llm_features['brand']:
            old_brand = analysis.brand.brand
            analysis.brand.brand = llm_features['brand']
            analysis.brand.confidence = llm_features.get('confidence', 0.95)
            logger.info(f"品牌覆盖: {old_brand} -> {analysis.brand.brand}")

        if 'category' in llm_features and llm_features['category']:
            old_category = analysis.category.category
            analysis.category.category = llm_features['category']
            analysis.category.confidence = llm_features.get('confidence', 0.95)
            logger.info(f"类别覆盖: {old_category} -> {analysis.category.category}")

        if 'material' in llm_features and llm_features['material']:
            old_material = analysis.material.material
            analysis.material.material = llm_features['material']
            analysis.material.confidence = llm_features.get('confidence', 0.95)
            logger.info(f"材质覆盖: {old_material} -> {analysis.material.material}")

        if 'primary_color' in llm_features and llm_features['primary_color']:
            old_color = analysis.colors.primary_color
            analysis.colors.primary_color = llm_features['primary_color']
            if 'secondary_colors' in llm_features:
                colors = [(llm_features['primary_color'], 0.6)]
                for color in llm_features['secondary_colors'][:2]:
                    colors.append((color, 0.2))
                analysis.colors.dominant_colors = colors
            logger.info(f"颜色覆盖: {old_color} -> {analysis.colors.primary_color}")

        if 'dirt_level' in llm_features:
            old_dirt = analysis.dirt.dirt_level
            analysis.dirt.dirt_level = llm_features['dirt_level']
            logger.info(f"脏污程度覆盖: {old_dirt} -> {analysis.dirt.dirt_level}")

        if 'has_stains' in llm_features:
            analysis.dirt.has_stains = llm_features['has_stains']

        logger.info("LLM特征已成功应用到分析结果")
    except Exception as e:
        logger.error(f"应用LLM特征失败: {e}")


def get_default_recommendations(analysis: ShoeAnalysisResult) -> Dict[str, str]:
    washing = """### 所需工具
- 软毛刷
- 中性洗涤剂
- 干净毛巾
- 水盆

### 洗涤步骤

#### 步骤1：预处理
用干软毛刷轻轻刷去表面灰尘和浮土。

#### 步骤2：配置清洁液
中性洗涤剂与温水按1:10比例稀释。

#### 步骤3：清洁鞋面
用软毛刷蘸取清洁液，轻轻刷洗鞋面。

#### 步骤4：擦拭晾干
用干净毛巾擦去多余水分，置于阴凉通风处自然晾干。

### 注意事项
- 避免使用含漂白成分的洗涤剂
- 不要直接暴晒
- 避免机洗"""

    care = """- 定期清洁保养，延长使用寿命
- 存放时放入鞋撑保持形状
- 避免长时间暴晒
- 保持干燥通风
- 轮换穿着，避免连续多日穿同一双"""

    return {
        'washing': washing,
        'care': care
    }


def encode_image_to_base64(image: np.ndarray, max_size: tuple = (1024, 1024), quality: int = 85) -> str:
    try:
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(rgb_image)

        if pil_image.size[0] > max_size[0] or pil_image.size[1] > max_size[1]:
            pil_image.thumbnail(max_size, Image.Resampling.LANCZOS)

        buffer = io.BytesIO()
        pil_image.save(buffer, format='JPEG', quality=quality)
        buffer.seek(0)

        encoded = base64.b64encode(buffer.read()).decode('utf-8')
        return encoded
    except Exception as e:
        logger.warning(f"图片压缩失败: {e}，使用原始图片")
        _, buffer = cv2.imencode('.jpg', image)
        encoded = base64.b64encode(buffer).decode('utf-8')
        return encoded
