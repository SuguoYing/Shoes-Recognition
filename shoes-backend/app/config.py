"""
全局配置模块：集中管理应用的所有配置项，支持从环境变量读取，并提供单例获取方式。

本模块使用 Pydantic Settings 实现配置管理，支持：
1. 从 .env 文件加载环境变量
2. 类型检查和验证
3. 默认值设置
4. 单例模式获取配置实例

使用示例：
    from app.config import settings
    print(settings.APP_NAME)
    print(settings.DATABASE_URL)
"""

from functools import lru_cache
from typing import List, Optional, ClassVar, Union
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic_core import Url


class Settings(BaseSettings):
    """
    应用配置类，所有配置项均在此声明，可通过.env文件或环境变量覆盖默认值。
    
    属性说明：
        - 所有大写属性对应环境变量名
        - Field() 用于添加验证规则和描述
        - 默认值在环境变量未设置时使用
    """
    
    # ==================== Pydantic配置 ====================
    model_config = SettingsConfigDict(
        env_file=".env",          # 指定环境变量文件路径
        env_file_encoding="utf-8", # 文件编码
        case_sensitive=True,       # 环境变量区分大小写
        extra="ignore"             # 忽略未声明的额外字段
    )

    # ==================== 应用基础配置 ====================
    APP_NAME: str = Field(
        default="智能鞋类识别系统",
        description="应用名称，用于API文档和日志显示"
    )
    APP_VERSION: str = Field(
        default="1.0.0",
        description="应用版本号，遵循语义化版本规范"
    )
    APP_DESCRIPTION: str = Field(
        default="基于AI的智能鞋类识别与洗护建议平台",
        description="应用描述，显示在API文档中"
    )
    DEBUG: bool = Field(
        default=False,
        description="是否开启调试模式，生产环境必须设置为False"
    )
    ENVIRONMENT: str = Field(
        default="development",
        pattern=r"^(development|testing|production)$",
        description="运行环境：development(开发)/testing(测试)/production(生产)"
    )
    
    # ==================== 服务器配置 ====================
    HOST: str = Field(
        default="0.0.0.0",
        description="服务监听地址，0.0.0.0表示监听所有网络接口"
    )
    PORT: int = Field(
        default=8000,
        ge=1,
        le=65535,
        description="服务监听端口，范围1-65535"
    )
    WORKERS: int = Field(
        default=4,
        ge=1,
        description="Uvicorn工作进程数，建议设置为CPU核心数"
    )
    
    # ==================== 安全配置 ====================
    SECRET_KEY: str = Field(
        default="your-super-secret-key-at-least-32-characters-long",
        min_length=32,
        description="JWT签名密钥，长度至少32位，生产环境务必修改并使用随机字符串"
    )
    ALGORITHM: str = Field(
        default="HS256",
        description="JWT加密算法，支持HS256/HS384/HS512"
    )
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=30,
        ge=1,
        description="访问令牌过期时间（分钟），建议30-60分钟"
    )
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(
        default=7,
        ge=1,
        description="刷新令牌过期时间（天），建议7-30天"
    )
    BCRYPT_ROUNDS: int = Field(
        default=12,
        ge=4,
        le=31,
        description="密码加密轮数，数值越大越安全但越慢，建议10-14"
    )
    
    # ==================== 数据库配置 (MySQL + aiomysql) ====================
    DATABASE_URL: str = Field(
        default="mysql+aiomysql://root:password@localhost:3306/shoe_recognition",
        description="MySQL异步连接串，格式：mysql+aiomysql://用户:密码@主机:端口/数据库名"
    )
    DATABASE_POOL_SIZE: int = Field(
        default=20,
        ge=1,
        description="数据库连接池大小，根据并发量调整"
    )
    DATABASE_MAX_OVERFLOW: int = Field(
        default=30,
        ge=0,
        description="连接池溢出上限，当连接池满时允许额外创建的连接数"
    )
    DATABASE_POOL_RECYCLE: int = Field(
        default=3600,
        ge=0,
        description="连接回收时间（秒），超过此时间的连接会被回收重建"
    )
    DATABASE_ECHO: bool = Field(
        default=False,
        description="是否打印SQL语句，仅调试时开启"
    )
    
    # ==================== CORS跨域配置 ====================
    CORS_ORIGINS: str = Field(
        default="http://localhost:3000,http://localhost:5173,http://127.0.0.1:5173",
        description="允许的跨域源列表，多个域名用逗号分隔"
    )
    CORS_ALLOW_CREDENTIALS: bool = Field(
        default=True,
        description="是否允许跨域请求携带凭证（cookies等）"
    )
    
    def get_cors_origins(self) -> List[str]:
        """
        获取解析后的CORS源列表
        
        Returns:
            List[str]: 跨域源列表
        """
        if not self.CORS_ORIGINS:
            return ["http://localhost:3000"]
        return [i.strip() for i in self.CORS_ORIGINS.split(",") if i.strip()]

    # ==================== 文件上传配置 ====================
    UPLOAD_DIR: str = Field(
        default="uploads",
        description="上传文件保存目录，相对于项目根目录"
    )
    MAX_UPLOAD_SIZE: int = Field(
        default=10 * 1024 * 1024,  # 10MB
        ge=1,
        description="单文件最大上传大小（字节），默认10MB"
    )
    # 允许上传的图片MIME类型列表
    ALLOWED_IMAGE_TYPES: List[str] = ["image/jpeg", "image/png", "image/webp"]
    
    # ==================== AI模型配置 ====================
    # YOLOv11 模型配置
    # YOLOv11 是 Ultralytics 推出的最新版本，相比 YOLOv8 有更好的精度和速度
    # 模型下载地址: https://github.com/ultralytics/assets/releases
    # 可用模型: yolo11n.pt (nano), yolo11s.pt (small), yolo11m.pt (medium), yolo11l.pt (large), yolo11x.pt (xlarge)
    AI_MODEL_PATH: str = Field(
        default="models/yolo11n.pt",
        description="YOLOv11模型文件路径，支持.pt或.onnx格式。推荐使用 yolo11n.pt (轻量级) 或 yolo11m.pt (平衡型)"
    )
    AI_CONFIDENCE_THRESHOLD: float = Field(
        default=0.7,
        ge=0.0,
        le=1.0,
        description="识别置信度阈值，高于此值才认为识别有效，范围0-1"
    )
    
    # ==================== 分页配置 ====================
    DEFAULT_PAGE_SIZE: int = Field(
        default=10,
        ge=1,
        le=1000,
        description="默认每页条数，用于分页查询"
    )
    MAX_PAGE_SIZE: int = Field(
        default=100,
        ge=1,
        le=10000,
        description="每页最大条数，防止接口被滥用"
    )

    # ==================== OpenAI配置 ====================
    OPENAI_API_KEY: Optional[str] = Field(
        default=None,
        description="OpenAI API密钥，用于调用GPT等大模型服务"
    )
    OPENAI_BASE_URL: Optional[str] = Field(
        default="https://api.openai.com/v1",
        description="OpenAI API基础URL，可配置为代理地址或其他兼容API"
    )
    OPENAI_MODEL: str = Field(
        default="gpt-4o-mini",
        description="默认使用的OpenAI模型名称"
    )
    OPENAI_TEMPERATURE: float = Field(
        default=0.7,
        ge=0.0,
        le=2.0,
        description="模型温度参数，控制输出随机性，范围0-2"
    )
    OPENAI_MAX_TOKENS: int = Field(
        default=2000,
        ge=1,
        le=8000,
        description="最大生成token数"
    )
    OPENAI_TIMEOUT: int = Field(
        default=30,
        ge=1,
        description="API请求超时时间（秒）"
    )


@lru_cache()
def get_settings() -> Settings:
    """
    获取全局配置单例
    
    使用functools.lru_cache装饰器实现缓存：
        - 首次调用时创建Settings实例并缓存
        - 后续调用直接返回缓存的实例
        - 避免重复读取环境变量文件
    
    Returns:
        Settings: 配置实例
        
    使用示例：
        settings = get_settings()
        print(settings.APP_NAME)
    """
    return Settings()


# 全局配置实例
# 项目中统一通过 `from app.config import settings` 引用
settings = get_settings()
