"""
数据库连接模块

本模块负责：
1. 创建异步数据库引擎（Engine）
2. 配置连接池参数
3. 创建异步会话工厂（SessionMaker）
4. 提供依赖注入函数供FastAPI路由使用
5. 提供数据库初始化函数

使用示例：
    # 在路由中使用数据库会话
    @router.get("/users")
    async def get_users(db: AsyncSession = Depends(get_db)):
        result = await db.execute(select(User))
        return result.scalars().all()
"""

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    async_sessionmaker
)
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool
from sqlalchemy import text
from typing import AsyncGenerator

from app.config import settings
from sqlmodel import SQLModel


engine = create_async_engine(
    str(settings.DATABASE_URL),
    echo=settings.DATABASE_ECHO,
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_MAX_OVERFLOW,
    pool_recycle=settings.DATABASE_POOL_RECYCLE,
    pool_pre_ping=True,
)


AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False
)


Base = SQLModel


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    获取数据库会话的依赖注入函数
    
    用于FastAPI的Depends，为每个请求提供独立的数据库会话。
    自动处理事务提交、回滚和连接关闭。
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def create_database():
    """
    创建数据库（如果不存在）
    
    连接到 MySQL 服务器（不指定数据库），创建数据库。
    """
    from sqlalchemy.ext.asyncio import create_async_engine as create_engine
    
    db_url = str(settings.DATABASE_URL)
    db_name = db_url.rsplit('/', 1)[-1]
    server_url = db_url.rsplit('/', 1)[0]
    
    temp_engine = create_engine(server_url, echo=True)
    
    async with temp_engine.begin() as conn:
        await conn.execute(text(
            f"CREATE DATABASE IF NOT EXISTS {db_name} "
            f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        ))
        print(f"✅ 数据库 '{db_name}' 已创建或已存在")
    
    await temp_engine.dispose()


async def init_db():
    """
    初始化数据库表结构
    
    根据所有继承自Base的模型类创建对应的数据表。
    仅在应用首次启动或需要重建表结构时调用。
    """
    from app.models.user import User
    from app.models.image import Image
    from app.models.detection_task import DetectionTask
    from app.models.user_supplement import UserSupplement
    from app.models.shoe_instance import ShoeInstance
    from app.models.model_inference import ModelInference
    from app.models.llm_suggestion import LLMSuggestion
    from app.models.user_correction import UserCorrection
    from app.models.model_registry import ModelRegistry
    from app.models.user_favorite import UserFavorite
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    print("✅ 所有数据库表创建成功！")


async def init_default_data():
    """
    初始化默认数据
    
    创建默认管理员账户和模型注册记录。
    """
    from passlib.context import CryptContext
    from app.models.user import User
    from app.models.model_registry import ModelRegistry
    import uuid
    
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    async with AsyncSessionLocal() as session:
        try:
            admin_exists = await session.execute(
                text("SELECT user_id FROM users WHERE username = 'admin'")
            )
            if not admin_exists.scalar():
                admin = User(
                    user_id=str(uuid.uuid4()),
                    username="admin",
                    email="admin@shoecare.com",
                    password_hash=pwd_context.hash("admin123"),
                    nickname="超级管理员",
                    role=3,
                    is_active=True
                )
                session.add(admin)
                print("✅ 创建默认管理员账户: admin / admin123")
            
            models_data = [
                {
                    "model_id": str(uuid.uuid4()),
                    "model_type": "yolo",
                    "name": "YOLOv11n-Shoe",
                    "version": "v2.0",
                    "description": "YOLOv11n鞋子目标检测模型，定位图片中的鞋子位置并裁切",
                    "is_default": True,
                    "is_active": True
                },
                {
                    "model_id": str(uuid.uuid4()),
                    "model_type": "brand",
                    "name": "YOLOv11n-Brand",
                    "version": "v1.5",
                    "description": "YOLOv11n品牌识别模型，识别Nike/Adidas等10个品牌",
                    "is_default": True,
                    "is_active": True
                },
                {
                    "model_id": str(uuid.uuid4()),
                    "model_type": "classifier",
                    "name": "ResNet34-ShoeType",
                    "version": "v4.0",
                    "description": "FastAI微调ResNet34鞋型分类模型，可识别36种鞋型，准确率89.6%",
                    "is_default": True,
                    "is_active": True
                },
                {
                    "model_id": str(uuid.uuid4()),
                    "model_type": "color",
                    "name": "HSV-KMeans",
                    "version": "v1.0",
                    "description": "HSV色彩空间+K-means聚类颜色提取算法",
                    "is_default": True,
                    "is_active": True
                },
                {
                    "model_id": str(uuid.uuid4()),
                    "model_type": "material",
                    "name": "MultiFeature-Fusion",
                    "version": "v1.0",
                    "description": "多特征融合材质识别算法（颜色+纹理+边缘）",
                    "is_default": True,
                    "is_active": True
                },
                {
                    "model_id": str(uuid.uuid4()),
                    "model_type": "llm",
                    "name": "Doubao-Seed-2.0",
                    "version": "lite-260215",
                    "description": "字节豆包大语言模型，生成洗涤建议和特征修正",
                    "is_default": True,
                    "is_active": True
                }
            ]
            
            for model_data in models_data:
                exists = await session.execute(
                    text("SELECT model_id FROM model_registry WHERE model_type = :model_type"),
                    {"model_type": model_data["model_type"]}
                )
                existing = exists.scalar()
                if existing:
                    await session.execute(
                        text("""UPDATE model_registry 
                                SET name = :name, version = :version, description = :description,
                                    is_default = :is_default, is_active = :is_active, updated_at = NOW()
                                WHERE model_id = :model_id"""),
                        {
                            "name": model_data["name"],
                            "version": model_data["version"],
                            "description": model_data["description"],
                            "is_default": model_data["is_default"],
                            "is_active": model_data["is_active"],
                            "model_id": existing
                        }
                    )
                    print(f"✅ 更新模型: {model_data['name']} ({model_data['version']})")
                else:
                    model = ModelRegistry(**model_data)
                    session.add(model)
                    print(f"✅ 注册模型: {model_data['name']} ({model_data['version']})")
            
            await session.commit()
            print("✅ 默认数据初始化完成！")
            
        except Exception as e:
            await session.rollback()
            print(f"❌ 初始化默认数据失败: {e}")
            raise


async def setup_database():
    """
    完整的数据库设置流程
    
    1. 创建数据库（如果不存在）
    2. 创建所有表
    3. 初始化默认数据
    """
    print("=" * 50)
    print("开始初始化数据库...")
    print("=" * 50)
    
    print("\n📋 创建数据库...")
    await create_database()
    
    print("\n📋 创建数据库表...")
    await init_db()
    
    print("\n📋 初始化默认数据...")
    await init_default_data()
    
    print("\n" + "=" * 50)
    print("✅ 数据库初始化完成！")
    print("=" * 50)


async def drop_all_tables():
    """
    删除所有表（危险操作，仅用于开发测试）
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    print("⚠️ 所有数据库表已删除！")
