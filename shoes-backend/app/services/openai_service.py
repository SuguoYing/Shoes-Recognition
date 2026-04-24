"""
OpenAI 大模型服务模块

用于调用 OpenAI API 提供智能功能：
- 洗护建议生成
- 图像分析
- 智能问答
"""

import json
import logging
from typing import Optional, List, Dict, Any, AsyncGenerator
from dataclasses import dataclass

# 尝试导入 openai
try:
    from openai import AsyncOpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from app.config import settings

logger = logging.getLogger(__name__)


@dataclass
class ChatMessage:
    """聊天消息数据类"""
    role: str  # system, user, assistant
    content: str


class OpenAIService:
    """
    OpenAI 服务类
    
    提供与 OpenAI API 的交互功能，包括：
    - 文本对话
    - 流式对话
    - 图像分析
    - 洗护建议生成
    
    特性：
        - 单例模式管理客户端实例
        - 异步API调用
        - 自动错误处理
    """
    
    _instance = None
    _client = None
    
    def __new__(cls):
        """单例模式实现"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """初始化服务"""
        if not OPENAI_AVAILABLE:
            raise ImportError("OpenAI 未安装，请先安装: pip install openai")
        
        self.api_key = settings.OPENAI_API_KEY
        self.base_url = settings.OPENAI_BASE_URL
        self.model = settings.OPENAI_MODEL
        self.temperature = settings.OPENAI_TEMPERATURE
        self.max_tokens = settings.OPENAI_MAX_TOKENS
        self.timeout = settings.OPENAI_TIMEOUT
        
        # 延迟初始化客户端
        if OpenAIService._client is None:
            self._init_client()
    
    def _init_client(self):
        """初始化 OpenAI 客户端"""
        if not self.api_key or self.api_key == "your-openai-api-key-here":
            raise ValueError("OpenAI API密钥未配置，请在.env文件中设置 OPENAI_API_KEY")
        
        OpenAIService._client = AsyncOpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            timeout=self.timeout
        )
        logger.info(f"OpenAI 客户端初始化成功，使用模型: {self.model}")
    
    @property
    def client(self) -> AsyncOpenAI:
        """获取客户端实例"""
        if OpenAIService._client is None:
            self._init_client()
        return OpenAIService._client
    
    async def chat(
        self,
        message: str,
        system_prompt: Optional[str] = None,
        history: Optional[List[ChatMessage]] = None
    ) -> str:
        """
        发送聊天消息

        Args:
            message: 用户消息
            system_prompt: 系统提示词（豆包API可能不支持system角色，会合并到用户消息中）
            history: 历史消息列表

        Returns:
            str: AI回复内容

        使用示例:
            response = await service.chat("如何清洗运动鞋？")
        """
        messages = []

        # 豆包API可能不支持system角色，将系统提示合并到用户消息中
        system_content = system_prompt or "你是一位专业的鞋类护理专家，擅长提供鞋子清洗、保养和护理建议。"

        # 添加历史消息
        if history:
            for msg in history:
                messages.append({"role": msg.role, "content": msg.content})

        # 添加用户消息（包含系统提示）
        full_message = f"{system_content}\n\n用户问题：{message}" if system_content else message
        messages.append({"role": "user", "content": full_message})

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )

            return response.choices[0].message.content

        except Exception as e:
            logger.error(f"OpenAI API调用失败: {e}")
            raise
    
    async def chat_stream(
        self,
        message: str,
        system_prompt: Optional[str] = None
    ) -> AsyncGenerator[str, None]:
        """
        流式聊天

        Args:
            message: 用户消息
            system_prompt: 系统提示词（豆包API可能不支持system角色，会合并到用户消息中）

        Yields:
            str: 流式返回的文本片段

        """
        # 豆包API可能不支持system角色，将系统提示合并到用户消息中
        system_content = system_prompt or "你是一位专业的鞋类护理专家，擅长提供鞋子清洗、保养和护理建议。"
        full_message = f"{system_content}\n\n用户问题：{message}" if system_content else message

        messages = [{"role": "user", "content": full_message}]

        try:
            stream = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                stream=True
            )

            async for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content

        except Exception as e:
            logger.error(f"OpenAI API流式调用失败: {e}")
            raise
    
    async def analyze_shoe_image(
        self,
        image_url: str,
        shoe_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        分析鞋子图片

        Args:
            image_url: 图片URL或base64编码
            shoe_type: 鞋子类型（可选）

        Returns:
            Dict: 分析结果

        使用示例:
            result = await service.analyze_shoe_image("https://example.com/shoe.jpg")
        """
        shoe_info = f"这是一双{shoe_type}。" if shoe_type else ""

        prompt = f"""{shoe_info}请分析这张鞋子图片，提供以下信息：
1. 材质判断
2. 脏污程度评估
3. 清洗难度
4. 推荐的清洗方法
5. 注意事项

请以JSON格式返回：
{{
    "material": "材质",
    "dirt_level": "脏污程度",
    "difficulty": "清洗难度",
    "method": "推荐清洗方法",
    "warnings": ["注意事项1", "注意事项2"]
}}"""

        try:
            # 使用豆包 API responses.create 格式
            response = await self.client.responses.create(
                model=self.model,
                input=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "input_image",
                                "image_url": image_url
                            },
                            {
                                "type": "input_text",
                                "text": prompt
                            }
                        ]
                    }
                ]
            )

            # 从响应中提取文本内容
            content = ""
            if hasattr(response, 'output') and response.output:
                for item in response.output:
                    if hasattr(item, 'content') and item.content:
                        for content_item in item.content:
                            if hasattr(content_item, 'text') and content_item.text:
                                content += content_item.text

            # 尝试解析JSON
            try:
                # 提取JSON部分
                if "```json" in content:
                    json_str = content.split("```json")[1].split("```")[0]
                elif "```" in content:
                    json_str = content.split("```")[1].split("```")[0]
                else:
                    json_str = content

                result = json.loads(json_str.strip())
                return result
            except json.JSONDecodeError:
                # 返回原始文本
                return {"analysis": content}

        except Exception as e:
            logger.error(f"图片分析失败: {e}")
            raise
    
    async def generate_wash_advice(
        self,
        shoe_type: str,
        material: Optional[str] = None,
        dirt_level: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        生成洗护建议
        
        Args:
            shoe_type: 鞋子类型（如：运动鞋、皮鞋）
            material: 材质（可选）
            dirt_level: 脏污程度（可选）
            
        Returns:
            Dict: 洗护建议
            
        使用示例:
            advice = await service.generate_wash_advice("运动鞋", "网面", "轻度")
        """
        material_info = f"材质：{material}。" if material else ""
        dirt_info = f"脏污程度：{dirt_level}。" if dirt_level else ""
        
        prompt = f"""请为这双{shoe_type}提供详细的洗护建议。
{material_info}{dirt_info}

请包含以下内容：
1. 清洗步骤（详细步骤）
2. 推荐工具和清洁剂
3. 清洗注意事项
4. 保养建议
5. 预计清洗时间

请以JSON格式返回：
{{
    "steps": ["步骤1", "步骤2", ...],
    "tools": ["工具1", "工具2", ...],
    "warnings": ["注意事项1", ...],
    "maintenance": "保养建议",
    "estimated_time": "预计时间"
}}"""

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一位专业的鞋类护理专家，提供详细、实用的洗护建议。"
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            content = response.choices[0].message.content
            
            # 尝试解析JSON
            try:
                if "```json" in content:
                    json_str = content.split("```json")[1].split("```")[0]
                elif "```" in content:
                    json_str = content.split("```")[1].split("```")[0]
                else:
                    json_str = content
                
                result = json.loads(json_str.strip())
                return result
            except json.JSONDecodeError:
                return {"advice": content}
                
        except Exception as e:
            logger.error(f"生成洗护建议失败: {e}")
            raise


# 全局服务实例
_openai_service: Optional[OpenAIService] = None


def get_openai_service() -> OpenAIService:
    """
    获取 OpenAI 服务实例（单例）
    
    Returns:
        OpenAIService: OpenAI服务实例
        
    使用示例:
        service = get_openai_service()
        response = await service.chat("你好")
    """
    global _openai_service
    if _openai_service is None:
        _openai_service = OpenAIService()
    return _openai_service


# 便捷函数
async def chat_with_ai(message: str, system_prompt: Optional[str] = None) -> str:
    """
    便捷函数：快速与AI对话
    
    Args:
        message: 用户消息
        system_prompt: 系统提示词
        
    Returns:
        str: AI回复
        
    使用示例:
        response = await chat_with_ai("如何清洗运动鞋？")
    """
    service = get_openai_service()
    return await service.chat(message, system_prompt)
