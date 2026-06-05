"""
数据库初始化脚本

使用 SQLModel/SQLAlchemy 创建所有数据库表。

使用方法:
    python scripts/init_db.py
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlmodel import SQLModel
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.config import settings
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


async def create_tables():
    """创建所有数据库表"""
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=True,
        future=True
    )
    
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    
    print("✅ 所有数据库表创建成功！")
    
    await engine.dispose()


async def init_default_data():
    """初始化默认数据"""
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=True,
        future=True
    )
    
    async_session = sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False
    )
    
    async with async_session() as session:
        from passlib.context import CryptContext
        import uuid
        
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        
        admin_exists = await session.execute(
            "SELECT user_id FROM users WHERE username = 'admin'"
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
                "description": "鞋子检测模型",
                "is_default": True,
                "is_active": True
            },
            {
                "model_id": str(uuid.uuid4()),
                "model_type": "classifier",
                "name": "EfficientNet-B3",
                "version": "v2.1",
                "description": "鞋型分类模型",
                "is_default": True,
                "is_active": True
            },
            {
                "model_id": str(uuid.uuid4()),
                "model_type": "brand",
                "name": "BrandNet",
                "version": "v1.5",
                "description": "品牌识别模型",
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
                f"SELECT model_id FROM model_registry WHERE model_type = '{model_data['model_type']}' AND version = '{model_data['version']}'"
            )
            if not exists.scalar():
                model = ModelRegistry(**model_data)
                session.add(model)
                print(f"✅ 注册模型: {model_data['name']} ({model_data['version']})")
        
        await session.commit()
    
    await engine.dispose()


async def main():
    """主函数"""
    print("=" * 50)
    print("开始初始化数据库...")
    print("=" * 50)
    
    print("\n📋 创建数据库表...")
    await create_tables()
    
    print("\n📋 初始化默认数据...")
    await init_default_data()
    
    print("\n" + "=" * 50)
    print("✅ 数据库初始化完成！")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())
