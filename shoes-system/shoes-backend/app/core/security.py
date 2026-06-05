"""
安全认证模块

本模块提供安全相关的功能：
1. 密码哈希和验证
2. JWT Token 生成和解析
3. Token 过期管理

使用示例：
    from app.core.security import get_password_hash, verify_password, create_access_token

    # 密码哈希
    hashed = get_password_hash("password123")

    # 验证密码
    is_valid = verify_password("password123", hashed)

    # 生成 Token
    token = create_access_token(data={"sub": user.id})
"""

from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.config import settings


# 密码哈希上下文
# 使用 bcrypt 算法，自动处理盐值
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    验证密码

    比较明文密码与哈希密码是否匹配。

    Args:
        plain_password: 明文密码
        hashed_password: 哈希后的密码

    Returns:
        bool: 密码是否匹配

    使用示例：
        if verify_password("password123", user.hashed_password):
            print("密码正确")
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    生成密码哈希

    使用 bcrypt 算法对密码进行哈希处理。
    自动生成随机盐值并包含在哈希结果中。

    Args:
        password: 明文密码

    Returns:
        str: 哈希后的密码

    使用示例：
        hashed = get_password_hash("password123")
        # 存储 hashed 到数据库
    """
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    创建访问令牌

    生成 JWT 访问令牌，用于 API 认证。
    Token 中包含用户标识和过期时间。

    Args:
        data: 要编码的数据，通常包含 {"sub": user_id}
        expires_delta: 过期时间增量，不指定则使用默认配置

    Returns:
        str: JWT 访问令牌

    使用示例：
        token = create_access_token(data={"sub": "user_123"})
        # 或指定过期时间
        token = create_access_token(
            data={"sub": "user_123"},
            expires_delta=timedelta(hours=1)
        )
    """
    to_encode = data.copy()

    # 设置过期时间
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    # 添加标准声明
    to_encode.update({"exp": expire, "type": "access"})

    # 编码 JWT
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def create_refresh_token(data: dict) -> str:
    """
    创建刷新令牌

    生成 JWT 刷新令牌，用于获取新的访问令牌。
    刷新令牌的有效期比访问令牌长。

    Args:
        data: 要编码的数据，通常包含 {"sub": user_id}

    Returns:
        str: JWT 刷新令牌

    使用示例：
        refresh_token = create_refresh_token(data={"sub": "user_123"})
    """
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode = data.copy()
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> Optional[dict]:
    """
    解析令牌

    解析 JWT 令牌，返回其中的数据。
    如果令牌无效或已过期，返回 None。

    Args:
        token: JWT 令牌字符串

    Returns:
        Optional[dict]: 令牌中的数据，解析失败返回 None

    使用示例：
        payload = decode_token(token)
        if payload:
            user_id = payload.get("sub")
            token_type = payload.get("type")  # "access" 或 "refresh"
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None
