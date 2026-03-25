"""
会议管理 API 路由

提供会议的 CRUD 操作和控制功能
"""

import asyncio
import json
import logging
import uuid

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from backend.database import get_db, AsyncSessionLocal
from backend.models.meeting import Meeting
from backend.models.message import MeetingMessage
from backend.schemas.meeting import (
    MeetingCreate,
    MeetingResponse,
    MeetingListResponse,
    MeetingBulkDeleteRequest,
    MeetingBulkDeleteResponse,
)
from backend.schemas.message import MessageListResponse, MessageResponse
from backend.agents.base_agent import AgentConfig, AgentRole, AgentPersonality
from backend.agents.agent_factory import AgentFactory
from backend.agents.card_agent import CardBasedAgent
from backend.llm.registry import ProviderRegistry
from backend.meeting.controller import MeetingController
from backend.models.role_card import RoleCard
from backend.models.flow_template import FlowTemplate
from backend.config import settings

# 配置日志
logger = logging.getLogger(__name__)

# 创建路由器
router = APIRouter(prefix="/api/meetings", tags=["meetings"])

# 存储活动的会议控制器（内存中）
active_meetings: dict[str, MeetingController] = {}

# 创建全局提供商注册中心
_registry: ProviderRegistry | None = None


def _sort_cards_by_requested_order(cards: list[RoleCard], role_card_ids: list[str]) -> list[RoleCard]:
    """按用户选择顺序稳定排序角色卡"""
    card_by_id = {card.id: card for card in cards}
    return [card_by_id[card_id] for card_id in role_card_ids if card_id in card_by_id]


def get_registry() -> ProviderRegistry:
    """获取或创建 LLM 提供商注册中心"""
    global _registry
    if _registry is None:
        _registry = ProviderRegistry(settings)
    return _registry


def reset_registry() -> None:
    """重置 Provider Registry，强制下次调用 get_registry() 时重建"""
    global _registry
    _registry = None


@router.post("/", response_model=MeetingResponse)
async def create_meeting(
    data: MeetingCreate,
    db: AsyncSession = Depends(get_db),
):
    """创建新会议"""
    meeting_id = uuid.uuid4().hex

    # 将智能体配置转为字典列表
    agent_configs_list = [cfg.model_dump() for cfg in data.agent_configs] if data.agent_configs else []

    # 新路径：从角色卡构建 agent_configs 供前端显示
    if data.role_card_ids and not agent_configs_list:
        card_result = await db.execute(
            select(RoleCard).where(RoleCard.id.in_(data.role_card_ids))
        )
        cards = _sort_cards_by_requested_order(card_result.scalars().all(), data.role_card_ids)
        for card in cards:
            role_name = "moderator" if card.is_moderator else ("judge" if card.is_judge else card.function_type)
            agent_configs_list.append({
                "name": card.name,
                "role": role_name,
                "provider": card.provider,
                "model_id": card.model_id,
                "personality": {"temperature": card.temperature},
            })

    meeting = Meeting(
        id=meeting_id,
        title=data.title,
        topic=data.topic,
        mode=data.mode,
        status="pending",
        agent_configs=agent_configs_list,
        template_id=data.template_id,
        role_card_ids=data.role_card_ids,
    )

    db.add(meeting)
    await db.flush()
    await db.refresh(meeting)

    logger.info(f"创建会议成功: {meeting_id}, 主题: {data.topic}")

    return MeetingResponse.model_validate(meeting)


@router.get("/", response_model=MeetingListResponse)
async def list_meetings(
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
):
    """获取会议列表"""
    # 查询总数
    count_result = await db.execute(select(func.count()).select_from(Meeting))
    total = count_result.scalar_one()

    # 查询列表
    query = (
        select(Meeting)
        .order_by(Meeting.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(query)
    meetings = result.scalars().all()

    return MeetingListResponse(
        meetings=[MeetingResponse.model_validate(m) for m in meetings],
        total=total,
    )


def _terminate_active_meeting_if_needed(meeting_id: str) -> None:
    """若会议仍在运行，先终止内存中的 controller"""
    controller = active_meetings.pop(meeting_id, None)
    if controller:
        controller.terminate()


@router.post("/bulk-delete", response_model=MeetingBulkDeleteResponse)
async def bulk_delete_meetings(
    data: MeetingBulkDeleteRequest,
    db: AsyncSession = Depends(get_db),
):
    """批量删除会议历史记录及其关联消息/知识源/报告"""
    result = await db.execute(select(Meeting).where(Meeting.id.in_(data.ids)))
    meetings = result.scalars().all()
    meeting_by_id = {meeting.id: meeting for meeting in meetings}

    deleted_ids: list[str] = []
    skipped_ids: list[str] = []

    for meeting_id in data.ids:
        meeting = meeting_by_id.get(meeting_id)
        if not meeting:
            skipped_ids.append(meeting_id)
            continue

        _terminate_active_meeting_if_needed(meeting_id)
        await db.delete(meeting)
        deleted_ids.append(meeting_id)

    await db.flush()

    logger.info("批量删除会议成功: %s", deleted_ids)

    return MeetingBulkDeleteResponse(
        status="success",
        message=f"已删除 {len(deleted_ids)} 条会议历史",
        deleted_count=len(deleted_ids),
        deleted_ids=deleted_ids,
        skipped_ids=skipped_ids,
    )


@router.get("/{meeting_id}", response_model=MeetingResponse)
async def get_meeting(
    meeting_id: str,
    db: AsyncSession = Depends(get_db),
):
    """获取会议详情"""
    result = await db.execute(select(Meeting).where(Meeting.id == meeting_id))
    meeting = result.scalar_one_or_none()

    if not meeting:
        raise HTTPException(status_code=404, detail="会议不存在")

    return MeetingResponse.model_validate(meeting)


@router.get("/{meeting_id}/messages", response_model=MessageListResponse)
async def get_meeting_messages(
    meeting_id: str,
    db: AsyncSession = Depends(get_db),
):
    """获取会议的所有消息"""
    # 验证会议存在
    meeting_result = await db.execute(
        select(Meeting).where(Meeting.id == meeting_id)
    )
    if not meeting_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="会议不存在")

    # 查询消息
    query = (
        select(MeetingMessage)
        .where(MeetingMessage.meeting_id == meeting_id)
        .order_by(MeetingMessage.sequence.asc())
    )
    result = await db.execute(query)
    messages = result.scalars().all()

    return MessageListResponse(
        messages=[MessageResponse.model_validate(m) for m in messages],
        total=len(messages),
    )


@router.delete("/{meeting_id}")
async def delete_meeting(
    meeting_id: str,
    db: AsyncSession = Depends(get_db),
):
    """删除会议历史记录及其关联消息/知识源/报告"""
    _terminate_active_meeting_if_needed(meeting_id)

    result = await db.execute(select(Meeting).where(Meeting.id == meeting_id))
    meeting = result.scalar_one_or_none()

    if not meeting:
        raise HTTPException(status_code=404, detail="会议不存在")

    await db.delete(meeting)
    await db.flush()

    logger.info(f"删除会议成功: {meeting_id}")

    return {"status": "success", "message": "会议历史记录已删除", "meeting_id": meeting_id}


@router.post("/{meeting_id}/start")
async def start_meeting(
    meeting_id: str,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """启动会议讨论"""
    # 检查是否已在运行
    if meeting_id in active_meetings:
        raise HTTPException(status_code=400, detail="会议已在运行中")

    # 加载会议
    result = await db.execute(select(Meeting).where(Meeting.id == meeting_id))
    meeting = result.scalar_one_or_none()

    if not meeting:
        raise HTTPException(status_code=404, detail="会议不存在")

    if meeting.status in ("completed", "terminated"):
        raise HTTPException(status_code=400, detail="会议已结束，无法重新启动")

    # 获取提供商注册中心
    registry = get_registry()

    agents = []
    judge = None
    template = None
    turn_strategy = "round_robin"

    # 判断走新路径还是旧路径
    use_new_path = meeting.template_id and meeting.role_card_ids

    if use_new_path:
        # === 新路径：模板 + 角色卡 ===
        # 加载流程模板
        tmpl_result = await db.execute(
            select(FlowTemplate).where(FlowTemplate.id == meeting.template_id)
        )
        template = tmpl_result.scalar_one_or_none()
        if not template:
            raise HTTPException(status_code=404, detail="流程模板不存在")

        turn_strategy = template.turn_strategy

        # 加载角色卡
        card_result = await db.execute(
            select(RoleCard).where(RoleCard.id.in_(meeting.role_card_ids))
        )
        cards = _sort_cards_by_requested_order(card_result.scalars().all(), meeting.role_card_ids)
        if not cards:
            raise HTTPException(status_code=400, detail="未找到有效的角色卡")

        for card in cards:
            try:
                provider = registry.get_provider(card.provider)
                agent = CardBasedAgent(card, provider)

                if card.is_judge:
                    judge = agent
                else:
                    agents.append(agent)
            except Exception as e:
                logger.error(f"创建角色卡智能体失败: {card.name}, 错误: {e}")
                raise HTTPException(
                    status_code=500,
                    detail=f"创建角色卡智能体 {card.name} 失败: {e}",
                )

        # 如果模板要求评委但没有评委角色卡，自动创建
        if template.has_judge and judge is None:
            try:
                default_provider = registry.get_default()
                judge_config = AgentConfig(
                    name="评委",
                    role=AgentRole.JUDGE,
                    personality=AgentPersonality(temperature=0.3),
                )
                judge = AgentFactory.create(judge_config, default_provider)
            except Exception as e:
                logger.warning(f"创建默认评委失败: {e}")
                judge = None

    else:
        # === 旧路径：agent_configs ===
        agent_configs_data = meeting.agent_configs
        if not agent_configs_data:
            raise HTTPException(status_code=400, detail="会议没有配置智能体")

        for cfg_data in agent_configs_data:
            try:
                personality_data = cfg_data.get("personality") or {}
                personality = AgentPersonality(
                    temperature=personality_data.get("temperature", 0.7),
                    confidence_level=personality_data.get("confidence_level", 0.7),
                    argumentation_style=personality_data.get("argumentation_style", "balanced"),
                    openness_to_change=personality_data.get("openness_to_change", 0.5),
                    creativity_bias=personality_data.get("creativity_bias", 0.5),
                )

                agent_config = AgentConfig(
                    name=cfg_data["name"],
                    role=AgentRole(cfg_data["role"]),
                    provider=cfg_data.get("provider", "openai"),
                    model_id=cfg_data.get("model_id"),
                    system_prompt_override=cfg_data.get("system_prompt_override"),
                    personality=personality,
                )

                provider = registry.get_provider(agent_config.provider)
                agent = AgentFactory.create(agent_config, provider)

                if agent_config.role == AgentRole.JUDGE:
                    judge = agent
                else:
                    agents.append(agent)

            except Exception as e:
                logger.error(f"创建智能体失败: {cfg_data.get('name', '?')}, 错误: {e}")
                raise HTTPException(
                    status_code=500,
                    detail=f"创建智能体 {cfg_data.get('name', '?')} 失败: {e}",
                )

        # 如果没有配置 Judge，自动创建一个
        if judge is None:
            try:
                default_provider = registry.get_default()
                judge_config = AgentConfig(
                    name="评委",
                    role=AgentRole.JUDGE,
                    personality=AgentPersonality(temperature=0.3),
                )
                judge = AgentFactory.create(judge_config, default_provider)
            except Exception as e:
                logger.warning(f"创建默认评委失败，将不使用评委: {e}")
                judge = None

    if not agents:
        raise HTTPException(status_code=400, detail="没有可用的智能体")

    # 创建控制器
    controller = MeetingController(
        meeting_id=meeting_id,
        topic=meeting.topic,
        agents=agents,
        judge=judge,
        mode=meeting.mode,
        template=template,
        turn_strategy=turn_strategy,
    )

    active_meetings[meeting_id] = controller

    # 更新会议状态
    meeting.status = "running"
    if template and template.phases:
        meeting.current_phase = template.phases[0].get("name", "problem_introduction")
    else:
        meeting.current_phase = "problem_introduction"
    await db.flush()

    # 后台运行会议
    async def run_meeting_task():
        """后台任务：运行会议主循环"""
        try:
            await controller.run()
        except Exception as e:
            logger.error(f"会议运行错误: {meeting_id}, {e}")
        finally:
            # 更新数据库状态
            try:
                async with AsyncSessionLocal() as session:
                    result = await session.execute(
                        select(Meeting).where(Meeting.id == meeting_id)
                    )
                    mtg = result.scalar_one_or_none()
                    if mtg:
                        mtg.status = "completed" if not controller.is_terminated else "terminated"
                        await session.commit()
            except Exception as e:
                logger.error(f"更新会议状态失败: {e}")

            active_meetings.pop(meeting_id, None)

    background_tasks.add_task(run_meeting_task)

    logger.info(f"会议已启动: {meeting_id}")

    return {"status": "success", "message": "会议已启动", "meeting_id": meeting_id}


@router.post("/{meeting_id}/control")
async def control_meeting(
    meeting_id: str,
    action: str,
):
    """控制会议: pause, resume, stop, skip_phase"""
    controller = active_meetings.get(meeting_id)
    if not controller:
        raise HTTPException(status_code=404, detail="会议未在运行中")

    if action == "pause":
        controller.pause()
        # 立即同步状态到数据库
        await _update_meeting_status(meeting_id, "paused")
        message = "会议已暂停"
    elif action == "resume":
        controller.resume()
        await _update_meeting_status(meeting_id, "running")
        message = "会议已恢复"
    elif action == "stop":
        controller.terminate()
        # 立即同步状态到数据库，不等 controller 退出
        await _update_meeting_status(meeting_id, "terminated")
        active_meetings.pop(meeting_id, None)
        message = "会议已终止"
    elif action == "skip_phase":
        controller.skip_phase()
        message = "已跳过当前阶段"
    else:
        raise HTTPException(
            status_code=400,
            detail=f"未知的控制动作: {action}",
        )

    return {"status": "success", "message": message, "action": action}


async def _update_meeting_status(meeting_id: str, status: str) -> None:
    """立即将会议状态同步到数据库"""
    try:
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(Meeting).where(Meeting.id == meeting_id)
            )
            mtg = result.scalar_one_or_none()
            if mtg:
                mtg.status = status
                await session.commit()
    except Exception as e:
        logger.error(f"同步会议状态失败: {e}")
