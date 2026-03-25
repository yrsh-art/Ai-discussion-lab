"""
知识源管理 API 路由

提供知识源的添加和查询功能
"""

import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.database import get_db
from backend.models.meeting import Meeting
from backend.models.knowledge import KnowledgeSource
from backend.schemas.knowledge import KnowledgeSourceCreate, KnowledgeSourceResponse

# 配置日志
logger = logging.getLogger(__name__)

# 创建路由器
router = APIRouter(prefix="/api/knowledge", tags=["knowledge"])


@router.post("/{meeting_id}/sources", response_model=KnowledgeSourceResponse)
async def add_knowledge_source(
    meeting_id: str,
    data: KnowledgeSourceCreate,
    db: AsyncSession = Depends(get_db),
):
    """添加知识源到会议"""
    # 验证会议存在
    result = await db.execute(select(Meeting).where(Meeting.id == meeting_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="会议不存在")

    # 创建知识源
    source = KnowledgeSource(
        meeting_id=meeting_id,
        source_type=data.source_type,
        title=data.title,
        url=data.url,
        raw_content=data.raw_content,
    )

    db.add(source)
    await db.flush()
    await db.refresh(source)

    logger.info(f"添加知识源成功: meeting_id={meeting_id}, title={data.title}")

    return KnowledgeSourceResponse.model_validate(source)


@router.get("/{meeting_id}/sources")
async def list_knowledge_sources(
    meeting_id: str,
    db: AsyncSession = Depends(get_db),
):
    """获取会议的知识源列表"""
    # 验证会议存在
    result = await db.execute(select(Meeting).where(Meeting.id == meeting_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="会议不存在")

    # 查询知识源
    query = (
        select(KnowledgeSource)
        .where(KnowledgeSource.meeting_id == meeting_id)
        .order_by(KnowledgeSource.created_at.asc())
    )
    result = await db.execute(query)
    sources = result.scalars().all()

    return {
        "sources": [KnowledgeSourceResponse.model_validate(s) for s in sources],
        "total": len(sources),
    }
