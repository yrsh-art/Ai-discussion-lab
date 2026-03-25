"""
WebSocket API 路由

提供实时通信功能，用于会议的实时消息推送和用户交互。
"""

import json
import asyncio
import logging
from typing import Dict, List

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from backend.api.meetings import active_meetings
from backend.meeting.controller import MeetingController
from backend.database import AsyncSessionLocal
from backend.models.message import MeetingMessage

# 配置日志
logger = logging.getLogger(__name__)

# 创建路由器
router = APIRouter(tags=["websocket"])


class ConnectionManager:
    """
    WebSocket 连接管理器

    负责管理所有活动的 WebSocket 连接，支持按会议 ID 分组广播消息。
    """

    def __init__(self):
        """初始化连接管理器"""
        # 存储活动连接：meeting_id -> WebSocket 连接列表
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, meeting_id: str):
        """
        接受新的 WebSocket 连接

        Args:
            websocket: WebSocket 连接对象
            meeting_id: 会议 ID
        """
        await websocket.accept()

        if meeting_id not in self.active_connections:
            self.active_connections[meeting_id] = []

        self.active_connections[meeting_id].append(websocket)
        logger.info(
            f"WebSocket 连接已建立: meeting_id={meeting_id}, "
            f"当前连接数={len(self.active_connections[meeting_id])}"
        )

    def disconnect(self, websocket: WebSocket, meeting_id: str):
        """
        断开 WebSocket 连接

        Args:
            websocket: WebSocket 连接对象
            meeting_id: 会议 ID
        """
        if meeting_id in self.active_connections:
            if websocket in self.active_connections[meeting_id]:
                self.active_connections[meeting_id].remove(websocket)
                logger.info(
                    f"WebSocket 连接已断开: meeting_id={meeting_id}, "
                    f"剩余连接数={len(self.active_connections[meeting_id])}"
                )

            # 如果该会议没有连接了，清理字典
            if not self.active_connections[meeting_id]:
                del self.active_connections[meeting_id]

    async def broadcast(self, meeting_id: str, message: dict):
        """
        向指定会议的所有连接广播消息

        Args:
            meeting_id: 会议 ID
            message: 要广播的消息（字典格式）
        """
        if meeting_id not in self.active_connections:
            return

        # 记录失败的连接，稍后移除
        dead_connections = []

        for connection in self.active_connections[meeting_id]:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.warning(f"发送消息失败，连接可能已断开: {str(e)}")
                dead_connections.append(connection)

        # 清理失败的连接
        for dead_conn in dead_connections:
            if dead_conn in self.active_connections[meeting_id]:
                self.active_connections[meeting_id].remove(dead_conn)


# 创建全局连接管理器实例
manager = ConnectionManager()


@router.websocket("/ws/meetings/{meeting_id}")
async def meeting_websocket(websocket: WebSocket, meeting_id: str):
    """
    会议 WebSocket 端点

    处理会议的实时通信，包括：
    - 接收客户端的控制命令
    - 推送智能体消息和会议状态更新

    Args:
        websocket: WebSocket 连接对象
        meeting_id: 会议 ID
    """
    await manager.connect(websocket, meeting_id)

    # 用于跟踪是否已设置回调
    callbacks_set = False
    poll_task = None

    async def _sync_current_phase(ctrl: MeetingController) -> None:
        current_phase = ctrl._get_current_phase_value()
        if not current_phase:
            return

        await websocket.send_json({
            "type": "phase_change",
            "previous_phase": None,
            "new_phase": current_phase,
            "message": "同步当前阶段"
        })

    async def _try_setup_callbacks() -> "MeetingController | None":
        """尝试获取 controller 并设置回调，返回 controller"""
        nonlocal callbacks_set
        ctrl = active_meetings.get(meeting_id)
        if ctrl and not callbacks_set:
            _setup_controller_callbacks(ctrl, meeting_id)
            callbacks_set = True
            logger.info(f"已为会议 {meeting_id} 设置 WebSocket 回调")
            await _sync_current_phase(ctrl)
        return ctrl

    async def _poll_for_controller():
        """后台轮询等待 controller 出现并设置回调"""
        nonlocal callbacks_set
        while not callbacks_set:
            await asyncio.sleep(0.5)
            ctrl = active_meetings.get(meeting_id)
            if ctrl:
                _setup_controller_callbacks(ctrl, meeting_id)
                callbacks_set = True
                logger.info(f"轮询成功：已为会议 {meeting_id} 设置 WebSocket 回调")
                await _sync_current_phase(ctrl)
                return

    try:
        # 如果会议控制器存在，设置 WebSocket 回调
        controller = await _try_setup_callbacks()
        if not controller:
            logger.info(f"会议 {meeting_id} 的控制器尚未创建，启动后台轮询等待")
            poll_task = asyncio.create_task(_poll_for_controller())

        # 发送连接成功消息
        await websocket.send_json({
            "type": "connected",
            "meeting_id": meeting_id,
            "message": "WebSocket 连接已建立"
        })

        # 持续监听客户端消息
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type")

            # 每次收到消息时尝试获取/刷新 controller
            controller = await _try_setup_callbacks()

            logger.debug(f"收到客户端消息: meeting_id={meeting_id}, type={msg_type}")

            # 处理用户注入评论
            if msg_type == "inject_comment":
                content = data.get("content", "")
                if controller and content:
                    await controller.inject_user_message(content)
                    logger.info(f"用户消息已注入: meeting_id={meeting_id}")
                elif not content:
                    logger.warning("收到空的注入消息")
                elif not controller:
                    logger.warning("控制器不存在，无法注入消息")

            # 处理会议控制命令
            elif msg_type == "control":
                action = data.get("action")
                if controller:
                    if action == "pause":
                        controller.pause()
                        logger.info(f"会议已暂停: meeting_id={meeting_id}")
                    elif action == "resume":
                        controller.resume()
                        logger.info(f"会议已恢复: meeting_id={meeting_id}")
                    elif action == "stop":
                        controller.terminate()
                        logger.info(f"会议已终止: meeting_id={meeting_id}")
                    elif action == "skip_phase":
                        controller.skip_phase()
                        logger.info(f"已跳过当前阶段: meeting_id={meeting_id}")
                    else:
                        logger.warning(f"未知的控制动作: {action}")
                else:
                    logger.warning("控制器不存在，无法执行控制命令")

            # 处理未知消息类型
            else:
                logger.warning(f"收到未知消息类型: {msg_type}")

    except WebSocketDisconnect:
        logger.info(f"客户端主动断开连接: meeting_id={meeting_id}")
        if poll_task and not poll_task.done():
            poll_task.cancel()
        manager.disconnect(websocket, meeting_id)

    except Exception as e:
        logger.error(f"WebSocket 错误: meeting_id={meeting_id}, error={str(e)}")
        if poll_task and not poll_task.done():
            poll_task.cancel()
        manager.disconnect(websocket, meeting_id)


def _setup_controller_callbacks(controller: MeetingController, meeting_id: str):
    """
    设置控制器的 WebSocket 回调函数

    将会议控制器的事件通过 WebSocket 推送给所有连接的客户端。

    Args:
        controller: 会议控制器实例
        meeting_id: 会议 ID
    """

    async def on_message(
        agent_name: str,
        agent_role: str,
        phase: str,
        content: str,
        sequence: int,
        msg_type: str
    ):
        """
        智能体消息回调

        当智能体发送完整消息时触发，同时持久化到数据库。
        """
        # 持久化消息到数据库
        try:
            async with AsyncSessionLocal() as session:
                db_msg = MeetingMessage(
                    meeting_id=meeting_id,
                    sequence=sequence,
                    agent_name=agent_name,
                    agent_role=agent_role,
                    phase=phase,
                    content=content,
                    message_type=msg_type,
                )
                session.add(db_msg)
                await session.commit()
        except Exception as e:
            logger.error(f"持久化消息失败: {e}")

        await manager.broadcast(meeting_id, {
            "type": "agent_message",
            "agent_name": agent_name,
            "agent_role": agent_role,
            "phase": phase,
            "content": content,
            "sequence": sequence,
            "message_type": msg_type,
            "is_complete": True
        })

    async def on_stream_chunk(
        agent_name: str,
        agent_role: str,
        chunk: str,
        sequence: int
    ):
        """
        流式输出块回调

        当智能体生成流式输出时触发，用于实时显示。
        """
        await manager.broadcast(meeting_id, {
            "type": "stream_chunk",
            "agent_name": agent_name,
            "agent_role": agent_role,
            "chunk": chunk,
            "sequence": sequence
        })

    async def on_phase_change(old_phase: str, new_phase: str, message: str):
        """
        阶段变更回调

        当会议阶段发生变化时触发。
        """
        await manager.broadcast(meeting_id, {
            "type": "phase_change",
            "previous_phase": old_phase,
            "new_phase": new_phase,
            "message": message
        })

    async def on_judge_evaluation(evaluation: dict):
        """
        评判结果回调

        当评判智能体评估讨论质量时触发。
        """
        await manager.broadcast(meeting_id, {
            "type": "judge_evaluation",
            "evaluation": evaluation
        })

    async def on_next_speaker(agent_name: str, agent_role: str, phase: str, reason: str):
        """
        下一位发言者通知

        当主持人真正指定了下一位发言者后触发。
        """
        await manager.broadcast(meeting_id, {
            "type": "next_speaker_selected",
            "agent_name": agent_name,
            "agent_role": agent_role,
            "phase": phase,
            "reason": reason,
        })

    async def on_meeting_ended(reason: str, summary: str):
        """
        会议结束回调

        当会议结束时触发。
        """
        await manager.broadcast(meeting_id, {
            "type": "meeting_ended",
            "reason": reason,
            "summary": summary
        })

    async def on_agent_typing(agent_name: str, agent_role: str):
        """
        智能体输入中回调

        当智能体开始思考/生成回复时触发，用于显示"正在输入"状态。
        """
        await manager.broadcast(meeting_id, {
            "type": "agent_typing",
            "agent_name": agent_name,
            "agent_role": agent_role
        })

    # 将所有回调函数注册到控制器
    controller.set_callbacks(
        on_message=on_message,
        on_stream_chunk=on_stream_chunk,
        on_phase_change=on_phase_change,
        on_judge_evaluation=on_judge_evaluation,
        on_meeting_ended=on_meeting_ended,
        on_agent_typing=on_agent_typing,
        on_next_speaker=on_next_speaker,
    )

    logger.info(f"WebSocket 回调已设置: meeting_id={meeting_id}")
