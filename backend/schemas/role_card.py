"""
角色卡 Pydantic Schema 定义
"""

from datetime import datetime

from pydantic import BaseModel, Field


class RoleCardCreate(BaseModel):
    """创建角色卡请求"""

    name: str = Field(..., description="角色名称", min_length=1, max_length=100)
    avatar: str | None = Field(default=None, description="头像 URL")
    function_type: str = Field(..., description="功能类型: creative|critical|analytical|practical|integrative")
    personality_prompt: str = Field(..., description="核心人格与行为描述", min_length=1)
    speaking_style: str | None = Field(default=None, description="说话风格描述")
    expertise_area: str | None = Field(default=None, description="专长领域")
    provider: str = Field(default="openai", description="LLM 提供商")
    model_id: str | None = Field(default=None, description="模型 ID")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="生成温度")
    creativity_bias: float = Field(default=0.5, ge=0.0, le=1.0)
    criticality_bias: float = Field(default=0.5, ge=0.0, le=1.0)
    analytical_bias: float = Field(default=0.5, ge=0.0, le=1.0)
    openness_to_change: float = Field(default=0.5, ge=0.0, le=1.0)
    is_moderator: bool = Field(default=False, description="是否为主持人")
    is_judge: bool = Field(default=False, description="是否为评委")


class RoleCardUpdate(BaseModel):
    """更新角色卡请求（所有字段可选）"""

    name: str | None = Field(default=None, max_length=100)
    avatar: str | None = None
    function_type: str | None = None
    personality_prompt: str | None = None
    speaking_style: str | None = None
    expertise_area: str | None = None
    provider: str | None = None
    model_id: str | None = None
    temperature: float | None = Field(default=None, ge=0.0, le=2.0)
    creativity_bias: float | None = Field(default=None, ge=0.0, le=1.0)
    criticality_bias: float | None = Field(default=None, ge=0.0, le=1.0)
    analytical_bias: float | None = Field(default=None, ge=0.0, le=1.0)
    openness_to_change: float | None = Field(default=None, ge=0.0, le=1.0)
    is_moderator: bool | None = None
    is_judge: bool | None = None


class RoleCardResponse(BaseModel):
    """角色卡响应"""

    id: str
    name: str
    avatar: str | None
    function_type: str
    personality_prompt: str
    speaking_style: str | None
    expertise_area: str | None
    provider: str
    model_id: str | None
    temperature: float
    creativity_bias: float
    criticality_bias: float
    analytical_bias: float
    openness_to_change: float
    is_preset: bool
    is_moderator: bool
    is_judge: bool
    created_at: datetime
    updated_at: datetime | None

    model_config = {"from_attributes": True}


class RoleCardListResponse(BaseModel):
    """角色卡列表响应"""

    role_cards: list[RoleCardResponse]
    total: int


class RoleCardBulkDeleteRequest(BaseModel):
    """批量删除角色卡请求"""

    ids: list[str] = Field(..., description="待删除角色卡 ID 列表", min_length=1)


class RoleCardBulkDeleteResponse(BaseModel):
    """批量删除角色卡响应"""

    status: str
    message: str
    deleted_count: int
    deleted_ids: list[str]
    skipped_ids: list[str] = Field(default_factory=list)
