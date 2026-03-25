"""
角色卡 CRUD API 路由
"""

import logging
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.database import get_db
from backend.models.role_card import RoleCard
from backend.schemas.role_card import (
    RoleCardCreate,
    RoleCardUpdate,
    RoleCardResponse,
    RoleCardListResponse,
    RoleCardBulkDeleteRequest,
    RoleCardBulkDeleteResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/role-cards", tags=["role-cards"])


@router.post("/", response_model=RoleCardResponse)
async def create_role_card(
    data: RoleCardCreate,
    db: AsyncSession = Depends(get_db),
):
    """创建角色卡"""
    card = RoleCard(
        id=uuid.uuid4().hex,
        name=data.name,
        avatar=data.avatar,
        function_type=data.function_type,
        personality_prompt=data.personality_prompt,
        speaking_style=data.speaking_style,
        expertise_area=data.expertise_area,
        provider=data.provider,
        model_id=data.model_id,
        temperature=data.temperature,
        creativity_bias=data.creativity_bias,
        criticality_bias=data.criticality_bias,
        analytical_bias=data.analytical_bias,
        openness_to_change=data.openness_to_change,
        is_preset=False,
        is_moderator=data.is_moderator,
        is_judge=data.is_judge,
    )

    db.add(card)
    await db.flush()
    await db.refresh(card)

    return RoleCardResponse.model_validate(card)


@router.get("/", response_model=RoleCardListResponse)
async def list_role_cards(
    preset_only: bool = Query(False, description="仅显示预设角色卡"),
    db: AsyncSession = Depends(get_db),
):
    """获取角色卡列表"""
    query = select(RoleCard)
    if preset_only:
        query = query.where(RoleCard.is_preset == True)
    query = query.order_by(RoleCard.created_at.asc())

    result = await db.execute(query)
    cards = result.scalars().all()

    return RoleCardListResponse(
        role_cards=[RoleCardResponse.model_validate(c) for c in cards],
        total=len(cards),
    )


@router.post("/bulk-delete", response_model=RoleCardBulkDeleteResponse)
async def bulk_delete_role_cards(
    data: RoleCardBulkDeleteRequest,
    db: AsyncSession = Depends(get_db),
):
    """批量删除角色卡（预设卡会自动跳过）"""
    result = await db.execute(select(RoleCard).where(RoleCard.id.in_(data.ids)))
    cards = result.scalars().all()
    card_by_id = {card.id: card for card in cards}

    deleted_ids: list[str] = []
    skipped_ids: list[str] = []

    for card_id in data.ids:
        card = card_by_id.get(card_id)
        if not card or card.is_preset:
            skipped_ids.append(card_id)
            continue

        await db.delete(card)
        deleted_ids.append(card_id)

    await db.flush()

    return RoleCardBulkDeleteResponse(
        status="success",
        message=f"已删除 {len(deleted_ids)} 张角色卡",
        deleted_count=len(deleted_ids),
        deleted_ids=deleted_ids,
        skipped_ids=skipped_ids,
    )


@router.get("/{card_id}", response_model=RoleCardResponse)
async def get_role_card(
    card_id: str,
    db: AsyncSession = Depends(get_db),
):
    """获取角色卡详情"""
    result = await db.execute(select(RoleCard).where(RoleCard.id == card_id))
    card = result.scalar_one_or_none()
    if not card:
        raise HTTPException(status_code=404, detail="角色卡不存在")
    return RoleCardResponse.model_validate(card)


@router.put("/{card_id}", response_model=RoleCardResponse)
async def update_role_card(
    card_id: str,
    data: RoleCardUpdate,
    db: AsyncSession = Depends(get_db),
):
    """更新角色卡"""
    result = await db.execute(select(RoleCard).where(RoleCard.id == card_id))
    card = result.scalar_one_or_none()
    if not card:
        raise HTTPException(status_code=404, detail="角色卡不存在")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(card, key, value)

    await db.flush()
    await db.refresh(card)

    return RoleCardResponse.model_validate(card)


@router.delete("/{card_id}")
async def delete_role_card(
    card_id: str,
    db: AsyncSession = Depends(get_db),
):
    """删除角色卡（预设卡不可删除）"""
    result = await db.execute(select(RoleCard).where(RoleCard.id == card_id))
    card = result.scalar_one_or_none()
    if not card:
        raise HTTPException(status_code=404, detail="角色卡不存在")
    if card.is_preset:
        raise HTTPException(status_code=400, detail="预设角色卡不可删除")

    await db.delete(card)
    await db.flush()

    return {"status": "success", "message": "角色卡已删除"}


@router.post("/{card_id}/duplicate", response_model=RoleCardResponse)
async def duplicate_role_card(
    card_id: str,
    db: AsyncSession = Depends(get_db),
):
    """复制角色卡"""
    result = await db.execute(select(RoleCard).where(RoleCard.id == card_id))
    card = result.scalar_one_or_none()
    if not card:
        raise HTTPException(status_code=404, detail="角色卡不存在")

    new_card = RoleCard(
        id=uuid.uuid4().hex,
        name=f"{card.name} (副本)",
        avatar=card.avatar,
        function_type=card.function_type,
        personality_prompt=card.personality_prompt,
        speaking_style=card.speaking_style,
        expertise_area=card.expertise_area,
        provider=card.provider,
        model_id=card.model_id,
        temperature=card.temperature,
        creativity_bias=card.creativity_bias,
        criticality_bias=card.criticality_bias,
        analytical_bias=card.analytical_bias,
        openness_to_change=card.openness_to_change,
        is_preset=False,
        is_moderator=card.is_moderator,
        is_judge=card.is_judge,
    )

    db.add(new_card)
    await db.flush()
    await db.refresh(new_card)

    return RoleCardResponse.model_validate(new_card)
