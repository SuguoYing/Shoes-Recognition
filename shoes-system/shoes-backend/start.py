#!/usr/bin/env python3
"""
智能鞋类识别系统 - FastAPI 启动脚本
用于便捷启动后端服务，支持多种运行模式
"""

import os
import sys
import argparse
import subprocess
from pathlib import Path


def get_project_root() -> Path:
    """获取项目根目录"""
    return Path(__file__).parent.absolute()


def check_virtual_env():
    """检查是否在虚拟环境中"""
    in_venv = hasattr(sys, 'real_prefix') or (
        hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix
    )
    if not in_venv:
        venv_path = get_project_root() / ".venv"
        if venv_path.exists():
            print("⚠️  建议激活虚拟环境后再运行：")
            print(f"   Windows: .venv\\Scripts\\activate")
            print(f"   Linux/Mac: source .venv/bin/activate")
            print()


def run_development_server(host: str = "0.0.0.0", port: int = 8000, reload: bool = True):
    """运行开发服务器（带热重载）"""
    print(f"🚀 启动开发服务器...")
    print(f"   地址: http://{host}:{port}")
    print(f"   文档: http://{host}:{port}/docs")
    print(f"   热重载: {'开启' if reload else '关闭'}")
    print("-" * 50)
    
    cmd = [
        sys.executable, "-m", "uvicorn",
        "app.main:app",
        "--host", host,
        "--port", str(port),
    ]
    
    if reload:
        cmd.append("--reload")
    
    try:
        subprocess.run(cmd, cwd=get_project_root())
    except KeyboardInterrupt:
        print("\n👋 服务器已停止")


def run_production_server(host: str = "0.0.0.0", port: int = 8000, workers: int = 4):
    """运行生产服务器（多进程）"""
    print(f"🚀 启动生产服务器...")
    print(f"   地址: http://{host}:{port}")
    print(f"   工作进程: {workers}")
    print("-" * 50)
    
    cmd = [
        sys.executable, "-m", "gunicorn",
        "app.main:app",
        "-w", str(workers),
        "-k", "uvicorn.workers.UvicornWorker",
        "-b", f"{host}:{port}",
    ]
    
    try:
        subprocess.run(cmd, cwd=get_project_root())
    except KeyboardInterrupt:
        print("\n👋 服务器已停止")


def init_database():
    """初始化数据库"""
    print("🗄️  初始化数据库...")
    
    # 导入并运行数据库初始化脚本
    sys.path.insert(0, str(get_project_root()))
    
    try:
        import asyncio
        from scripts.init_database import main as init_main
        
        asyncio.run(init_main())
    except Exception as e:
        print(f"❌ 数据库初始化失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def run_tests():
    """运行测试"""
    print("🧪 运行测试...")
    
    cmd = [sys.executable, "-m", "pytest", "tests/", "-v"]
    
    try:
        subprocess.run(cmd, cwd=get_project_root())
    except Exception as e:
        print(f"❌ 测试运行失败: {e}")


def show_help():
    """显示帮助信息"""
    help_text = """
╔══════════════════════════════════════════════════════════╗
║     智能鞋类识别系统 - FastAPI 启动脚本                  ║
╚══════════════════════════════════════════════════════════╝

用法:
    python start.py [命令] [选项]

命令:
    dev         启动开发服务器（默认，带热重载）
    prod        启动生产服务器（多进程模式）
    init        初始化数据库
    test        运行测试
    help        显示此帮助信息

选项:
    --host, -h      服务器主机地址 (默认: 0.0.0.0)
    --port, -p      服务器端口 (默认: 8000)
    --reload, -r    开启热重载 (开发模式默认开启)
    --workers, -w   工作进程数 (生产模式默认: 4)

示例:
    # 启动开发服务器
    python start.py dev
    
    # 指定端口启动
    python start.py dev --port 8080
    
    # 启动生产服务器
    python start.py prod --workers 8
    
    # 初始化数据库
    python start.py init

访问地址:
    API 文档: http://localhost:8000/docs
    备用文档: http://localhost:8000/redoc
    健康检查: http://localhost:8000/health
"""
    print(help_text)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="智能鞋类识别系统 - FastAPI 启动脚本",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "command",
        nargs="?",
        default="dev",
        choices=["dev", "prod", "init", "test", "help"],
        help="运行命令 (默认: dev)"
    )
    
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="服务器主机地址 (默认: 0.0.0.0)"
    )
    
    parser.add_argument(
        "--port", "-p",
        type=int,
        default=8000,
        help="服务器端口 (默认: 8000)"
    )
    
    parser.add_argument(
        "--reload", "-r",
        action="store_true",
        default=True,
        help="开启热重载 (开发模式)"
    )
    
    parser.add_argument(
        "--no-reload",
        action="store_true",
        help="关闭热重载"
    )
    
    parser.add_argument(
        "--workers", "-w",
        type=int,
        default=4,
        help="工作进程数 (生产模式, 默认: 4)"
    )
    
    args = parser.parse_args()
    
    # 切换到项目根目录
    os.chdir(get_project_root())
    
    # 检查虚拟环境
    check_virtual_env()
    
    # 处理命令
    if args.command == "help":
        show_help()
    elif args.command == "dev":
        reload = not args.no_reload if args.no_reload else args.reload
        run_development_server(args.host, args.port, reload)
    elif args.command == "prod":
        run_production_server(args.host, args.port, args.workers)
    elif args.command == "init":
        init_database()
    elif args.command == "test":
        run_tests()
    else:
        # 默认启动开发服务器
        run_development_server(args.host, args.port, True)


if __name__ == "__main__":
    main()
