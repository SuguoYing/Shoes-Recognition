#!/usr/bin/env python3
"""
数据库初始化脚本
用于创建数据库、表结构和插入初始数据
"""

import asyncio
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.absolute()
sys.path.insert(0, str(project_root))

from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel import SQLModel
from app.config import settings
from app.models.user import User, UserActivity
from app.models.recognition import RecognitionTask, RecognitionBatch
from app.models.washing import WashingPlan, WashingPlanFavorite, WashingPlanRating, ShoeShop

# 数据库连接URL（用于创建数据库）
# 从配置中提取基础连接信息，去掉数据库名
import re
_db_url = settings.DATABASE_URL
# 提取连接信息（不含数据库名）
_match = re.match(r'(mysql\+aiomysql://[^:]+:[^@]+@[^/]+)/(.+)', _db_url)
if _match:
    BASE_DATABASE_URL = _match.group(1) + "/"
    DATABASE_NAME = _match.group(2)
else:
    raise ValueError("无法解析数据库连接URL")


async def create_database():
    """创建数据库（如果不存在）"""
    print("📦 检查并创建数据库...")
    
    # 使用无数据库名的URL连接MySQL服务器
    engine = create_async_engine(
        BASE_DATABASE_URL,
        echo=False,
        isolation_level="AUTOCOMMIT"  # 允许执行CREATE DATABASE
    )
    
    from sqlalchemy import text
    
    async with engine.connect() as conn:
        # 检查数据库是否存在
        result = await conn.execute(
            text(f"SELECT SCHEMA_NAME FROM INFORMATION_SCHEMA.SCHEMATA WHERE SCHEMA_NAME = '{DATABASE_NAME}'")
        )
        if result.fetchone():
            print(f"   ✓ 数据库 '{DATABASE_NAME}' 已存在")
        else:
            # 创建数据库
            await conn.execute(text(f"CREATE DATABASE {DATABASE_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
            print(f"   ✓ 数据库 '{DATABASE_NAME}' 创建成功")
    
    await engine.dispose()


async def create_tables():
    """创建所有数据表"""
    print("\n📋 创建数据表...")
    
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=settings.DATABASE_ECHO
    )
    
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    
    await engine.dispose()
    print("   ✓ 所有数据表创建完成")


async def insert_initial_data():
    """插入初始数据"""
    print("\n🌱 插入初始数据...")
    
    from sqlalchemy.ext.asyncio import AsyncSession
    from sqlalchemy.orm import sessionmaker
    from app.core.security import get_password_hash
    
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with AsyncSessionLocal() as session:
        # 检查是否已有数据
        from sqlalchemy import select
        result = await session.execute(select(User))
        if result.scalars().first():
            print("   ℹ️  数据库中已有数据，跳过初始数据插入")
            await engine.dispose()
            return
        
        # 1. 创建管理员用户
        admin_user = User(
            username="admin",
            email="admin@shoecare.com",
            hashed_password=get_password_hash("admin123"),
            nickname="系统管理员",
            role="admin",
            is_active=True,
            is_superuser=True
        )
        session.add(admin_user)
        await session.flush()  # 获取admin的id
        
        # 2. 创建普通测试用户
        test_user = User(
            username="testuser",
            email="test@example.com",
            hashed_password=get_password_hash("test123"),
            nickname="测试用户",
            role="user",
            is_active=True,
            is_superuser=False
        )
        session.add(test_user)
        await session.flush()
        
        print(f"   ✓ 创建用户: admin, testuser")
        
        # 3. 创建示例识别任务
        sample_tasks = [
            RecognitionTask(
                user_id=test_user.id,
                original_image="/uploads/sample1.jpg",
                status="completed",
                progress=100,
                shoe_type="运动鞋",
                shoe_type_confidence=0.95,
                brand="Nike",
                brand_confidence=0.88,
                color="白色",
                material="网面",
                material_confidence=0.92,
                dirt_level="轻度",
                processing_time=2500
            ),
            RecognitionTask(
                user_id=test_user.id,
                original_image="/uploads/sample2.jpg",
                status="completed",
                progress=100,
                shoe_type="帆布鞋",
                shoe_type_confidence=0.98,
                brand="Converse",
                brand_confidence=0.95,
                color="黑色",
                material="帆布",
                material_confidence=0.97,
                dirt_level="中度",
                processing_time=3200
            )
        ]
        for task in sample_tasks:
            session.add(task)
        
        print(f"   ✓ 创建示例识别任务: {len(sample_tasks)} 条")
        
        await session.commit()
        print("   ✓ 初始数据插入完成")
    
    await engine.dispose()


async def main():
    """主函数"""
    print("=" * 60)
    print("🚀 智能鞋类识别系统 - 数据库初始化")
    print("=" * 60)
    
    try:
        # 1. 创建数据库
        await create_database()
        
        # 2. 创建数据表
        await create_tables()
        
        # 3. 插入初始数据
        await insert_initial_data()
        
        print("\n" + "=" * 60)
        print("✅ 数据库初始化完成！")
        print("=" * 60)
        print(f"\n数据库: {DATABASE_NAME}")
        print(f"连接URL: {settings.DATABASE_URL}")
        print("\n默认账号:")
        print("  管理员: admin / admin123")
        print("  测试用户: testuser / test123")
        print("\n你可以使用以下命令启动服务:")
        print("  python start.py")
        
    except Exception as e:
        print(f"\n❌ 初始化失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
