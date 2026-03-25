"""
研究报告 API 路由

提供研究报告的查询和生成功能
"""

import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.database import get_db
from backend.models.meeting import Meeting
from backend.models.message import MeetingMessage
from backend.models.report import ResearchReport
from backend.schemas.report import ReportResponse
from backend.reports.generator import ReportGenerator

# 配置日志
logger = logging.getLogger(__name__)

# 创建路由器
router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("/{meeting_id}", response_model=ReportResponse)
async def get_report(
    meeting_id: str,
    db: AsyncSession = Depends(get_db),
):
    """获取会议的研究报告"""
    # 查询报告
    result = await db.execute(
        select(ResearchReport).where(ResearchReport.meeting_id == meeting_id)
    )
    report = result.scalar_one_or_none()

    if not report:
        raise HTTPException(status_code=404, detail="该会议尚未生成研究报告")

    return ReportResponse.model_validate(report)


@router.post("/{meeting_id}/generate")
async def generate_report(
    meeting_id: str,
    db: AsyncSession = Depends(get_db),
):
    """生成会议的研究报告"""
    # 获取会议
    result = await db.execute(select(Meeting).where(Meeting.id == meeting_id))
    meeting = result.scalar_one_or_none()

    if not meeting:
        raise HTTPException(status_code=404, detail="会议不存在")

    if meeting.status not in ("completed", "terminated"):
        raise HTTPException(status_code=400, detail="只能为已结束的会议生成报告")

    # 获取所有消息
    msg_result = await db.execute(
        select(MeetingMessage)
        .where(MeetingMessage.meeting_id == meeting_id)
        .order_by(MeetingMessage.sequence.asc())
    )
    messages = msg_result.scalars().all()

    if not messages:
        raise HTTPException(status_code=400, detail="会议没有讨论消息")

    # 转换消息为字典列表
    msg_dicts = [
        {
            "agent_name": m.agent_name,
            "agent_role": m.agent_role,
            "phase": m.phase,
            "content": m.content,
        }
        for m in messages
    ]

    # 使用 LLM 生成报告
    try:
        from backend.api.meetings import get_registry
        registry = get_registry()
        provider = registry.get_default()
        generator = ReportGenerator(provider)

        report_content = await generator.generate(
            topic=meeting.topic,
            messages=msg_dicts,
            mode=meeting.mode,
        )
        markdown = generator.to_markdown(report_content)
    except Exception as e:
        logger.error(f"报告生成失败: {e}")
        raise HTTPException(status_code=500, detail=f"报告生成失败: {e}")

    # 保存或更新报告
    existing = await db.execute(
        select(ResearchReport).where(ResearchReport.meeting_id == meeting_id)
    )
    report = existing.scalar_one_or_none()

    if report:
        report.content = report_content
        report.markdown = markdown
    else:
        report = ResearchReport(
            meeting_id=meeting_id,
            content=report_content,
            markdown=markdown,
        )
        db.add(report)

    await db.flush()
    await db.refresh(report)

    logger.info(f"报告生成成功: meeting_id={meeting_id}")

    return ReportResponse.model_validate(report)
