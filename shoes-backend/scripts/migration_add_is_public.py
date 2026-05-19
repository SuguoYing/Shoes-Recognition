"""
数据库迁移脚本 - 添加 is_public 字段

为 detection_tasks 表添加 is_public 字段，用于支持社区功能。

使用方法:
    python scripts/migration_add_is_public.py
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text

from app.config import settings


async def add_is_public_column():
    """为 detection_tasks 表添加 is_public 字段"""
    engine = create_async_engine(
        str(settings.DATABASE_URL),
        echo=True
    )
    
    async with engine.begin() as conn:
        # 检查字段是否已存在
        result = await conn.execute(text("""
            SELECT COUNT(*) as count 
            FROM information_schema.columns 
            WHERE table_schema = DATABASE() 
            AND table_name = 'detection_tasks' 
            AND column_name = 'is_public'
        """))
        row = result.fetchone()
        
        if row and row[0] > 0:
            print("⚠️  is_public 字段已存在，无需添加")
            return
        
        # 添加 is_public 字段
        await conn.execute(text("""
            ALTER TABLE detection_tasks 
            ADD COLUMN is_public BOOLEAN NOT NULL DEFAULT FALSE 
            COMMENT '是否公开到社区'
        """))
        
        print("✅ 成功添加 is_public 字段到 detection_tasks 表")
    
    await engine.dispose()


async def main():
    """主函数"""
    print("=" * 50)
    print("数据库迁移：添加 is_public 字段")
    print("=" * 50)
    
    try:
        await add_is_public_column()
        print("\n✅ 迁移完成！")
    except Exception as e:
        print(f"\n❌ 迁移失败: {e}")
        raise
    
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())
