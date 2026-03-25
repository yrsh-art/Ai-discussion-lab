"""
流程模板 Pydantic Schema 定义
"""

from datetime import datetime

from pydantic import BaseModel, Field


class PhaseDefinition(BaseModel):
    """阶段定义"""

    name: str = Field(..., description="阶段标识")
    label: str = Field(..., description="阶段显示名")
    description: str = Field(default="", description="阶段描述")
    min_rounds: int = Field(default=1, ge=1, description="最少轮次")
    max_rounds: int = Field(default=5, ge=1, description="最多轮次")
    active_function_types: list[str] = Field(default_factory=list, description="活跃的功能类型")
    diversity_mode: str = Field(default="convergent", description="divergent|convergent")
    moderator_guidance: str = Field(default="", description="给主持人的引导")
    participant_guidance: str = Field(default="", description="给参与者的引导")


class FlowTemplateCreate(BaseModel):
    """创建流程模板请求"""

    name: str = Field(..., description="模板名称", min_length=1, max_length=200)
    description: str | None = Field(default=None, description="模板描述")
    scenario_type: str = Field(..., description="场景类型: research|debate|brainstorm|seminar")
    turn_strategy: str = Field(default="moderator_directed", description="发言策略")
    has_judge: bool = Field(default=True, description="是否启用评委")
    judge_frequency: int = Field(default=3, ge=1, description="评委评估频率")
    phases: list[PhaseDefinition] = Field(..., description="阶段定义列表", min_length=1)
    phase_transitions: dict[str, list[str]] | None = Field(default=None, description="阶段转换规则")
    min_participants: int = Field(default=2, ge=1)
    max_participants: int = Field(default=8, ge=1)
    required_function_types: list[str] | None = None


class FlowTemplateUpdate(BaseModel):
    """更新流程模板请求"""

    name: str | None = Field(default=None, max_length=200)
    description: str | None = None
    scenario_type: str | None = None
    turn_strategy: str | None = None
    has_judge: bool | None = None
    judge_frequency: int | None = Field(default=None, ge=1)
    phases: list[PhaseDefinition] | None = None
    phase_transitions: dict[str, list[str]] | None = None
    min_participants: int | None = Field(default=None, ge=1)
    max_participants: int | None = Field(default=None, ge=1)
    required_function_types: list[str] | None = None


class FlowTemplateResponse(BaseModel):
    """流程模板响应"""

    id: str
    name: str
    description: str | None
    scenario_type: str
    turn_strategy: str
    has_judge: bool
    judge_frequency: int
    phases: list[dict]
    phase_transitions: dict | None
    min_participants: int
    max_participants: int
    required_function_types: list[str] | None
    is_preset: bool
    created_at: datetime
    updated_at: datetime | None

    model_config = {"from_attributes": True}


class FlowTemplateListResponse(BaseModel):
    """流程模板列表响应"""

    flow_templates: list[FlowTemplateResponse]
    total: int


class FlowTemplateBulkDeleteRequest(BaseModel):
    """批量删除流程模板请求"""

    ids: list[str] = Field(..., description="待删除流程模板 ID 列表", min_length=1)


class FlowTemplateBulkDeleteResponse(BaseModel):
    """批量删除流程模板响应"""

    status: str
    message: str
    deleted_count: int
    deleted_ids: list[str]
    skipped_ids: list[str] = Field(default_factory=list)
