from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker, scoped_session

from .config import Settings


class Base(DeclarativeBase):
    pass


SessionLocal = scoped_session(sessionmaker(expire_on_commit=False))
engine = None


def init_db(settings: Settings) -> None:
    global engine
    engine = create_engine(settings.database_url, future=True)
    SessionLocal.configure(bind=engine)


def create_all() -> None:
    """
    开发环境下自动建表，生产环境推荐使用 Alembic 迁移。
    """
    global engine
    if engine is None:
        raise RuntimeError("Engine is not initialized. Call init_db() first.")

    # 延迟导入，避免循环依赖
    from ..models import (  # type: ignore  # noqa: WPS433,F401
        Workflow,
        WorkflowVersion,
        WorkflowRun,
        Node,
        Edge,
        NodeExecutionLog,
    )

    Base.metadata.create_all(bind=engine)
