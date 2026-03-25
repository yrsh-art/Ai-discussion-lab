"""数据库配置和会话管理模块

提供异步 SQLAlchemy 引擎、会话工厂和基础模型类
"""

from collections.abc import AsyncGenerator
from typing import Any

from sqlalchemy import MetaData
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from backend.config import settings

# 创建异步数据库引擎
# echo=True 可以在开发时输出 SQL 语句，生产环境建议设为 False
engine: AsyncEngine = create_async_engine(
    settings.database_url,
    echo=settings.log_level == "DEBUG",
    future=True,
)

# 创建异步会话工厂
# expire_on_commit=False 避免在提交后对象过期，减少额外查询
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)


# 定义命名约定，用于自动生成约束名称
convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

metadata = MetaData(naming_convention=convention)


class Base(DeclarativeBase):
    """ORM 模型基类

    所有数据库模型都应该继承此类
    使用自定义的 metadata 以确保一致的命名约定
    """

    metadata = metadata

    # 可以在这里添加通用的模型方法或属性
    def dict(self) -> dict[str, Any]:
        """将模型实例转换为字典"""
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """数据库会话依赖注入

    FastAPI 依赖项，用于在路由处理函数中获取数据库会话

    使用示例:
        @app.get("/items/")
        async def read_items(db: AsyncSession = Depends(get_db)):
            result = await db.execute(select(Item))
            return result.scalars().all()

    Yields:
        AsyncSession: 异步数据库会话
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


async def init_db() -> None:
    """初始化数据库

    创建所有定义的表结构
    应该在应用启动时调用
    """
    async with engine.begin() as conn:
        # 在生产环境中，建议使用 Alembic 进行数据库迁移
        # 这里使用 create_all 仅用于开发和测试
        await conn.run_sync(Base.metadata.create_all)
