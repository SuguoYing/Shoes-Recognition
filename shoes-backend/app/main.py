"""
FastAPI 应用主入口模块

本模块是应用的启动入口，负责：
1. 创建 FastAPI 应用实例
2. 配置应用生命周期（启动/关闭事件）
3. 注册中间件（CORS、静态文件等）
4. 注册API路由
5. 提供健康检查端点
6. 全局异常处理

启动方式：
    1. 使用 start.py: python start.py
    2. 直接运行: python app/main.py
    3. 使用 uvicorn: uvicorn app.main:app --reload

访问地址：
    - API文档: http://localhost:8000/docs
    - 备用文档: http://localhost:8000/redoc
    - 健康检查: http://localhost:8000/health
"""

import logging
import sys
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import os

from app.config import settings
from app.database import init_db, engine
from app.routers import api_router
from app.core.logging_config import setup_logging, get_logger
from app.core.exceptions import APIException

logger = get_logger(__name__)

# 应用启动标志，防止重复初始化
_app_initialized = False


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI 应用生命周期管理器
    """
    global _app_initialized

    setup_logging()

    # 防止重复初始化
    if _app_initialized:
        yield
        return

    _app_initialized = True
    logger.info("🚀 应用启动中...")

    try:
        await init_db()
        logger.info("✅ 数据库初始化完成")
    except Exception as e:
        logger.error(f"❌ 数据库初始化失败: {e}")
        raise

    yield

    logger.info("👋 应用关闭中...")

    try:
        await engine.dispose()
        logger.info("✅ 数据库连接池已关闭")
    except Exception as e:
        logger.error(f"❌ 关闭数据库连接池时出错: {e}")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=settings.APP_DESCRIPTION,
    lifespan=lifespan
)


@app.exception_handler(APIException)
async def api_exception_handler(request: Request, exc: APIException):
    """
    自定义API异常处理器
    """
    logger.warning(f"API异常: {exc.detail} - 路径: {request.url.path}")
    return JSONResponse(
        status_code=exc.status_code,
        content=exc.detail
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    全局异常处理器
    
    捕获所有未处理的异常，记录日志并返回统一格式的错误响应
    """
    logger.error(
        f"未处理的异常 - 路径: {request.url.path} - 方法: {request.method} - "
        f"异常类型: {type(exc).__name__} - 异常信息: {str(exc)}",
        exc_info=True
    )
    
    if settings.DEBUG:
        import traceback
        error_detail = {
            "message": "服务器内部错误",
            "error_type": type(exc).__name__,
            "error_message": str(exc),
            "traceback": traceback.format_exc().split("\n")
        }
    else:
        error_detail = {"message": "服务器内部错误，请稍后重试"}
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "code": 500,
            "message": "服务器内部错误",
            "data": error_detail if settings.DEBUG else None
        }
    )


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """
    请求日志中间件 - 记录每个HTTP请求的详细信息
    """
    start_time = time.time()
    
    client_host = request.client.host if request.client else "unknown"
    method = request.method
    url = str(request.url)
    path = request.url.path
    
    logger.info(f"➡️  请求开始 - {method} {path} - 客户端: {client_host}")
    
    try:
        response = await call_next(request)
        process_time = time.time() - start_time
        
        status_code = response.status_code
        
        if status_code >= 500:
            status_emoji = "❌"
            log_level = logger.error
        elif status_code >= 400:
            status_emoji = "⚠️"
            log_level = logger.warning
        else:
            status_emoji = "✅"
            log_level = logger.info
        
        log_level(
            f"{status_emoji} 请求结束 - {method} {path} - "
            f"状态码: {status_code} - 耗时: {process_time:.3f}s"
        )
        
        return response
        
    except Exception as exc:
        process_time = time.time() - start_time
        logger.error(
            f"❌ 请求异常 - {method} {path} - "
            f"异常: {type(exc).__name__} - 耗时: {process_time:.3f}s",
            exc_info=True
        )
        raise


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_cors_origins(),
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

app.mount(
    "/uploads",
    StaticFiles(directory=settings.UPLOAD_DIR),
    name="uploads"
)

app.include_router(
    api_router,
    prefix="/api"
)


@app.get("/health")
async def health_check():
    """
    健康检查端点
    """
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        app,
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
