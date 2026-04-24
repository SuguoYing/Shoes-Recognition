"""
异常处理模块

本模块定义自定义异常类，用于：
1. 统一 API 错误响应格式
2. 区分不同类型的错误（认证、权限、资源不存在等）
3. 提供友好的错误信息

使用示例：
    from app.core.exceptions import NotFoundException, ForbiddenException

    # 资源不存在
    raise NotFoundException("用户不存在")

    # 权限不足
    raise ForbiddenException("无权访问此资源")
"""

from fastapi import HTTPException, status


class APIException(HTTPException):
    """
    API 异常基类

    所有自定义 API 异常的基类，继承自 FastAPI 的 HTTPException。
    提供统一的错误响应格式。

    属性：
        code: 错误码
        message: 错误消息

    使用示例：
        raise APIException(code=400, message="请求参数错误")
    """
    def __init__(self, code: int = 400, message: str = "Bad Request"):
        super().__init__(status_code=code, detail={"code": code, "message": message})


class UnauthorizedException(APIException):
    """
    未认证异常

    当用户未登录或 Token 无效时抛出。
    HTTP 状态码：401

    使用示例：
        if not user:
            raise UnauthorizedException("请先登录")
    """
    def __init__(self, message: str = "Unauthorized"):
        super().__init__(code=401, message=message)


class ForbiddenException(APIException):
    """
    权限不足异常

    当用户已登录但没有访问权限时抛出。
    HTTP 状态码：403

    使用示例：
        if not user.is_admin:
            raise ForbiddenException("需要管理员权限")
    """
    def __init__(self, message: str = "Forbidden"):
        super().__init__(code=403, message=message)


class NotFoundException(APIException):
    """
    资源不存在异常

    当请求的资源不存在时抛出。
    HTTP 状态码：404

    使用示例：
        if not user:
            raise NotFoundException("用户不存在")
    """
    def __init__(self, message: str = "Not Found"):
        super().__init__(code=404, message=message)
