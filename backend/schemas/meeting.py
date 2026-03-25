"""
会议相关的 Pydantic Schema 定义

包含会议创建、更新、查询等操作的请求和响应模型
"""

from datetime import datetime

from pydantic import BaseModel, Field


class AgentConfigSchema(BaseModel):
    """智能体配置模型"""

    name: str = Field(..., description="智能体名称")
    role: str = Field(
        ...,
        description="角色: moderator, domain_expert, reviewer, ideator, experimentalist, summarizer",
    )
    provider: str = Field(default="openai", description="LLM 提供商")
    model_id: str | None = Field(default=None, description="模型 ID")
    system_prompt_override: str | None = Field(default=None, description="自定义系统提示词")
    personality: dict | None = Field(
        default=None,
        description="个性参数: temperature, confidence_level, argumentation_style, openness_to_change, creativity_bias",
    )


class MeetingCreate(BaseModel):
    """创建会议请求模型"""

    title: str = Field(..., description="会议标题", min_length=1, max_length=200)
    topic: str = Field(..., description="研究主题/问题", min_length=1)
    mode: str = Field(
        default="brainstorm",
        description="讨论模式: brainstorm, paper_discussion, research_proposal",
    )
    agent_configs: list[AgentConfigSchema] = Field(
        default_factory=list, description="智能体配置列表（旧路径）"
    )
    # P3: 新路径 - 模板 + 角色卡
    template_id: str | None = Field(default=None, description="流程模板 ID")
    role_card_ids: list[str] | None = Field(default=None, description="角色卡 ID 列表")


class MeetingResponse(BaseModel):
    """会议响应模型"""

    id: str
    title: str
    topic: str
    mode: str
    status: str
    current_phase: str | None
    agent_configs: dict | list
    template_id: str | None = None
    role_card_ids: list[str] | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class MeetingListResponse(BaseModel):
    """会议列表响应模型"""

    meetings: list[MeetingResponse]
    total: int


class MeetingBulkDeleteRequest(BaseModel):
    """批量删除会议请求"""

    ids: list[str] = Field(..., description="待删除会议 ID 列表", min_length=1)


class MeetingBulkDeleteResponse(BaseModel):
    """批量删除会议响应"""

    status: str
    message: str
    deleted_count: int
    deleted_ids: list[str]
    skipped_ids: list[str] = Field(default_factory=list)


class MeetingUpdate(BaseModel):
    """更新会议请求模型"""

    title: str | None = None
    topic: str | None = None
    status: str | None = None
