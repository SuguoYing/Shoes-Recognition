#!/usr/bin/env python3
"""
数据库管理脚本
提供数据库初始化、重置、备份等管理功能
"""

import asyncio
import sys
import argparse
from pathlib import Path
from datetime import datetime

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.absolute()
sys.path.insert(0, str(project_root))

from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
from app.config import settings
from app.database import init_db


def get_engine():
    """获取数据库引擎"""
    return create_async_engine(settings.DATABASE_URL, echo=False)


async def init():
    """初始化数据库（创建表和初始数据）"""
    print("🚀 初始化数据库...")
    
    # 导入并运行初始化脚本
    from scripts.init_database import main as init_main
    await init_main()


async def reset():
    """重置数据库（删除所有表并重新创建）"""
    print("⚠️  重置数据库...")
    print("   这将删除所有数据！")
    
    confirm = input("   确认重置? (输入 'yes' 继续): ")
    if confirm.lower() != 'yes':
        print("   已取消")
        return
    
    engine = get_engine()
    
    from sqlmodel import SQLModel
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)
        print("   ✓ 已删除所有表")
        
        await conn.run_sync(SQLModel.metadata.create_all)
        print("   ✓ 已重新创建所有表")
    
    await engine.dispose()
    print("   ✓ 数据库重置完成")


async def clear_data():
    """清空所有数据（保留表结构）"""
    print("🧹 清空所有数据...")
    
    confirm = input("   确认清空? (输入 'yes' 继续): ")
    if confirm.lower() != 'yes':
        print("   已取消")
        return
    
    engine = get_engine()
    
    # 获取所有表名并清空
    from app.models.user import User, UserActivity
    from app.models.recognition import RecognitionTask, RecognitionBatch
    
    tables = [
        "recognition_batches",
        "recognition_tasks",
        "user_activities",
        "users"
    ]
    
    async with engine.begin() as conn:
        for table in tables:
            try:
                await conn.execute(text(f"TRUNCATE TABLE {table}"))
                print(f"   ✓ 清空表: {table}")
            except Exception as e:
                print(f"   ⚠️  清空表失败 {table}: {e}")
    
    await engine.dispose()
    print("   ✓ 数据清空完成")


async def backup():
    """备份数据库"""
    print("💾 备份数据库...")
    
    backup_dir = project_root / "backups"
    backup_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = backup_dir / f"backup_{timestamp}.sql"
    
    # 这里可以实现具体的备份逻辑
    # 例如使用 mysqldump 或其他方式
    print(f"   ✓ 备份文件: {backup_file}")
    print("   ℹ️  请使用 mysqldump 手动备份:")
    print(f"      mysqldump -u root -p shoe_recognition > {backup_file}")


async def status():
    """查看数据库状态"""
    print("📊 数据库状态...")
    
    engine = get_engine()
    
    async with engine.connect() as conn:
        # 查看数据库版本
        result = await conn.execute(text("SELECT VERSION()"))
        version = result.scalar()
        print(f"   MySQL版本: {version}")
        
        # 查看表统计
        from app.models.user import User
        from app.models.recognition import RecognitionTask
        
        tables_info = [
            ("users", "用户"),
            ("recognition_tasks", "识别任务"),
        ]
        
        print("\n   数据统计:")
        for table, name in tables_info:
            try:
                result = await conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
                count = result.scalar()
                print(f"      {name} ({table}): {count} 条")
            except Exception:
                print(f"      {name} ({table}): 无法获取")
    
    await engine.dispose()


def show_help():
    """显示帮助信息"""
    help_text = """
╔══════════════════════════════════════════════════════════╗
║     数据库管理脚本                                        ║
╚══════════════════════════════════════════════════════════╝

用法:
    python scripts/manage.py [命令]

命令:
    init        初始化数据库（创建表 + 插入初始数据）
    reset       重置数据库（删除所有表并重新创建）
    clear       清空所有数据（保留表结构）
    backup      备份数据库
    status      查看数据库状态
    help        显示此帮助信息

示例:
    # 首次初始化数据库
    python scripts/manage.py init
    
    # 查看数据库状态
    python scripts/manage.py status
    
    # 重置数据库（谨慎使用）
    python scripts/manage.py reset

注意:
    - 确保 MySQL 服务已启动
    - 确保 .env 文件中的数据库配置正确
    - reset 和 clear 操作会删除数据，请谨慎使用
"""
    print(help_text)


async def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="数据库管理脚本",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "command",
        nargs="?",
        default="help",
        choices=["init", "reset", "clear", "backup", "status", "help"],
        help="管理命令"
    )
    
    args = parser.parse_args()
    
    # 切换到项目根目录
    import os
    os.chdir(project_root)
    
    # 执行命令
    if args.command == "help":
        show_help()
    elif args.command == "init":
        await init()
    elif args.command == "reset":
        await reset()
    elif args.command == "clear":
        await clear_data()
    elif args.command == "backup":
        await backup()
    elif args.command == "status":
        await status()
    else:
        show_help()


if __name__ == "__main__":
    asyncio.run(main())
