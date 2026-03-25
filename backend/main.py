"""FastAPI 应用主入口

创建和配置 FastAPI 应用实例，注册中间件和路由
"""

import logging
from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import settings
from backend.database import init_db

# 配置日志
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


async def _seed_preset_data() -> None:
    """写入预设角色卡和流程模板（仅首次启动时）"""
    from backend.database import AsyncSessionLocal
    from backend.models.role_card import RoleCard
    from backend.models.flow_template import FlowTemplate
    from backend.seeds.role_cards import PRESET_ROLE_CARDS
    from backend.seeds.flow_templates import PRESET_FLOW_TEMPLATES
    from sqlalchemy import select

    async with AsyncSessionLocal() as session:
        # 检查是否已有预设数据
        existing = await session.execute(
            select(RoleCard).where(RoleCard.is_preset == True).limit(1)
        )
        if existing.scalar_one_or_none() is None:
            for card_data in PRESET_ROLE_CARDS:
                session.add(RoleCard(**card_data))
            logger.info(f"已写入 {len(PRESET_ROLE_CARDS)} 张预设角色卡")

        existing_tmpl = await session.execute(
            select(FlowTemplate).where(FlowTemplate.is_preset == True).limit(1)
        )
        if existing_tmpl.scalar_one_or_none() is None:
            for tmpl_data in PRESET_FLOW_TEMPLATES:
                session.add(FlowTemplate(**tmpl_data))
            logger.info(f"已写入 {len(PRESET_FLOW_TEMPLATES)} 个预设流程模板")

        await session.commit()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """应用生命周期管理

    在应用启动时初始化数据库，在关闭时进行清理
    """
    # 启动时：初始化数据库
    await init_db()
    logger.info("数据库初始化完成")

    # 写入预设种子数据
    await _seed_preset_data()

    yield

    # 关闭时：清理活动会议
    from backend.api.meetings import active_meetings
    for meeting_id, controller in list(active_meetings.items()):
        controller.terminate()
        logger.info(f"已终止会议: {meeting_id}")
    active_meetings.clear()
    logger.info("应用关闭")


# 创建 FastAPI 应用实例
app = FastAPI(
    title="AI 研究讨论室",
    description="多智能体协作研究平台，支持多种大语言模型",
    version="0.1.0",
    lifespan=lifespan,
)

# 配置 CORS 中间件
# 开发环境允许所有来源，生产环境应该限制具体域名
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
from backend.api.meetings import router as meetings_router
from backend.api.agents import router as agents_router
from backend.api.knowledge import router as knowledge_router
from backend.api.reports import router as reports_router
from backend.api.ws import router as ws_router
from backend.api.settings import router as settings_router
from backend.api.presets import router as presets_router
from backend.api.role_cards import router as role_cards_router
from backend.api.flow_templates import router as flow_templates_router

app.include_router(meetings_router)
app.include_router(agents_router)
app.include_router(knowledge_router)
app.include_router(reports_router)
app.include_router(ws_router)
app.include_router(settings_router)
app.include_router(presets_router)
app.include_router(role_cards_router)
app.include_router(flow_templates_router)


@app.get("/api/health")
async def health_check() -> dict[str, str]:
    """健康检查端点"""
    return {
        "status": "healthy",
        "message": "AI 研究讨论室服务运行正常",
        "version": "0.1.0",
    }


@app.get("/")
async def root() -> dict[str, str]:
    """根路径 - 返回 API 基本信息"""
    return {
        "message": "欢迎使用 AI 研究讨论室 API",
        "docs": "/docs",
        "health": "/api/health",
    }
