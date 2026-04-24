"""
通用数据模式模块

本模块定义通用的 Pydantic 数据模式，用于：
1. 统一 API 响应格式
2. 分页查询参数和响应

使用示例：
    from app.schemas.common import ResponseModel, PaginatedResponse

    # 成功响应
    return ResponseModel(data=user_info)

    # 分页响应
    return PaginatedResponse(data=items, pagination={"total": 100, ...})
"""

from typing import Generic, TypeVar, Optional, List
from pydantic import BaseModel


# 泛型类型变量，用于响应模型
T = TypeVar("T")


class ResponseModel(BaseModel, Generic[T]):
    """
    通用 API 响应模型

    所有 API 接口的统一响应格式，包含状态码、消息和数据。

    属性：
        code: 状态码，200表示成功
        message: 响应消息
        data: 响应数据，泛型类型

    使用示例：
        # 成功响应
        return ResponseModel(data={"id": 1, "name": "test"})

        # 错误响应
        return ResponseModel(code=400, message="参数错误")

        # 带类型的响应
        return ResponseModel[UserInfo](data=user_info)
    """
    code: int = 200
    message: str = "success"
    data: Optional[T] = None


class PaginationParams(BaseModel):
    """
    分页查询参数

    用于分页查询接口的请求参数。

    属性：
        page: 页码，从1开始
        size: 每页数量

    使用示例：
        @router.get("/list")
        async def list_items(params: PaginationParams = Depends()):
            offset = (params.page - 1) * params.size
            items = await db.execute(select(Item).offset(offset).limit(params.size))
            return items
    """
    page: int = 1
    size: int = 10


class PaginationInfo(BaseModel):
    """
    分页信息

    用于响应中的分页元数据。

    属性：
        total: 总记录数
        page: 当前页码
        size: 每页数量
        pages: 总页数
    """
    total: int
    page: int
    size: int
    pages: int


class PaginatedResponse(BaseModel, Generic[T]):
    """
    分页响应模型

    用于返回分页数据的统一格式。

    属性：
        code: 状态码
        message: 响应消息
        data: 数据列表
        pagination: 分页信息

    使用示例：
        return PaginatedResponse[UserInfo](
            data=users,
            pagination={
                "total": 100,
                "page": 1,
                "size": 10,
                "pages": 10
            }
        )
    """
    code: int = 200
    message: str = "success"
    data: List[T]
    pagination: PaginationInfo
