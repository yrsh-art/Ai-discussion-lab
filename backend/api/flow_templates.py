"""
流程模板 CRUD API 路由
"""

import logging
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.database import get_db
from backend.models.flow_template import FlowTemplate
from backend.schemas.flow_template import (
    FlowTemplateCreate,
    FlowTemplateUpdate,
    FlowTemplateResponse,
    FlowTemplateListResponse,
    FlowTemplateBulkDeleteRequest,
    FlowTemplateBulkDeleteResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/flow-templates", tags=["flow-templates"])


@router.post("/", response_model=FlowTemplateResponse)
async def create_flow_template(
    data: FlowTemplateCreate,
    db: AsyncSession = Depends(get_db),
):
    """创建流程模板"""
    template = FlowTemplate(
        id=uuid.uuid4().hex,
        name=data.name,
        description=data.description,
        scenario_type=data.scenario_type,
        turn_strategy=data.turn_strategy,
        has_judge=data.has_judge,
        judge_frequency=data.judge_frequency,
        phases=[p.model_dump() for p in data.phases],
        phase_transitions=data.phase_transitions,
        min_participants=data.min_participants,
        max_participants=data.max_participants,
        required_function_types=data.required_function_types,
        is_preset=False,
    )

    db.add(template)
    await db.flush()
    await db.refresh(template)

    return FlowTemplateResponse.model_validate(template)


@router.get("/", response_model=FlowTemplateListResponse)
async def list_flow_templates(
    preset_only: bool = Query(False, description="仅显示预设模板"),
    db: AsyncSession = Depends(get_db),
):
    """获取流程模板列表"""
    query = select(FlowTemplate)
    if preset_only:
        query = query.where(FlowTemplate.is_preset == True)
    query = query.order_by(FlowTemplate.created_at.asc())

    result = await db.execute(query)
    templates = result.scalars().all()

    return FlowTemplateListResponse(
        flow_templates=[FlowTemplateResponse.model_validate(t) for t in templates],
        total=len(templates),
    )


@router.post("/bulk-delete", response_model=FlowTemplateBulkDeleteResponse)
async def bulk_delete_flow_templates(
    data: FlowTemplateBulkDeleteRequest,
    db: AsyncSession = Depends(get_db),
):
    """批量删除流程模板（预设模板会自动跳过）"""
    result = await db.execute(
        select(FlowTemplate).where(FlowTemplate.id.in_(data.ids))
    )
    templates = result.scalars().all()
    template_by_id = {template.id: template for template in templates}

    deleted_ids: list[str] = []
    skipped_ids: list[str] = []

    for template_id in data.ids:
        template = template_by_id.get(template_id)
        if not template or template.is_preset:
            skipped_ids.append(template_id)
            continue

        await db.delete(template)
        deleted_ids.append(template_id)

    await db.flush()

    return FlowTemplateBulkDeleteResponse(
        status="success",
        message=f"已删除 {len(deleted_ids)} 个流程模板",
        deleted_count=len(deleted_ids),
        deleted_ids=deleted_ids,
        skipped_ids=skipped_ids,
    )


@router.get("/{template_id}", response_model=FlowTemplateResponse)
async def get_flow_template(
    template_id: str,
    db: AsyncSession = Depends(get_db),
):
    """获取流程模板详情"""
    result = await db.execute(select(FlowTemplate).where(FlowTemplate.id == template_id))
    template = result.scalar_one_or_none()
    if not template:
        raise HTTPException(status_code=404, detail="流程模板不存在")
    return FlowTemplateResponse.model_validate(template)


@router.put("/{template_id}", response_model=FlowTemplateResponse)
async def update_flow_template(
    template_id: str,
    data: FlowTemplateUpdate,
    db: AsyncSession = Depends(get_db),
):
    """更新流程模板"""
    result = await db.execute(select(FlowTemplate).where(FlowTemplate.id == template_id))
    template = result.scalar_one_or_none()
    if not template:
        raise HTTPException(status_code=404, detail="流程模板不存在")

    update_data = data.model_dump(exclude_unset=True)
    if "phases" in update_data and update_data["phases"] is not None:
        update_data["phases"] = [
            p.model_dump() if hasattr(p, 'model_dump') else p
            for p in update_data["phases"]
        ]

    for key, value in update_data.items():
        setattr(template, key, value)

    await db.flush()
    await db.refresh(template)

    return FlowTemplateResponse.model_validate(template)


@router.delete("/{template_id}")
async def delete_flow_template(
    template_id: str,
    db: AsyncSession = Depends(get_db),
):
    """删除流程模板（预设模板不可删除）"""
    result = await db.execute(select(FlowTemplate).where(FlowTemplate.id == template_id))
    template = result.scalar_one_or_none()
    if not template:
        raise HTTPException(status_code=404, detail="流程模板不存在")
    if template.is_preset:
        raise HTTPException(status_code=400, detail="预设模板不可删除")

    await db.delete(template)
    await db.flush()

    return {"status": "success", "message": "流程模板已删除"}


@router.post("/{template_id}/duplicate", response_model=FlowTemplateResponse)
async def duplicate_flow_template(
    template_id: str,
    db: AsyncSession = Depends(get_db),
):
    """复制流程模板"""
    result = await db.execute(select(FlowTemplate).where(FlowTemplate.id == template_id))
    template = result.scalar_one_or_none()
    if not template:
        raise HTTPException(status_code=404, detail="流程模板不存在")

    new_template = FlowTemplate(
        id=uuid.uuid4().hex,
        name=f"{template.name} (副本)",
        description=template.description,
        scenario_type=template.scenario_type,
        turn_strategy=template.turn_strategy,
        has_judge=template.has_judge,
        judge_frequency=template.judge_frequency,
        phases=template.phases,
        phase_transitions=template.phase_transitions,
        min_participants=template.min_participants,
        max_participants=template.max_participants,
        required_function_types=template.required_function_types,
        is_preset=False,
    )

    db.add(new_template)
    await db.flush()
    await db.refresh(new_template)

    return FlowTemplateResponse.model_validate(new_template)
