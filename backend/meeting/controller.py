"""
会议控制器模块

核心编排引擎，协调状态机、发言管理、上下文构建和多样性引擎，
实现完整的会议流程控制。
"""

import asyncio
import json
import logging
import re
from typing import Any, Callable, Coroutine

from backend.meeting.state_machine import MeetingStateMachine, MeetingPhase
from backend.meeting.turn_manager import TurnManager
from backend.meeting.context_builder import ContextBuilder
from backend.meeting.diversity_engine import DiversityEngine
from backend.agents.base_agent import BaseAgent, AgentRole
from backend.database import AsyncSessionLocal
from backend.models.meeting import Meeting

from sqlalchemy import select

logger = logging.getLogger(__name__)


class MeetingController:
    """会议控制器 - 核心编排引擎"""

    def __init__(
        self,
        meeting_id: str,
        topic: str,
        agents: list[BaseAgent],
        judge: BaseAgent | None = None,
        mode: str = "brainstorm",
        knowledge_context: str | None = None,
        template: Any | None = None,
        turn_strategy: str = "round_robin",
    ):
        """
        初始化会议控制器

        Args:
            meeting_id: 会议唯一标识符
            topic: 会议主题
            agents: 参与会议的智能体列表
            judge: 评委智能体（可选）
            mode: 会议模式（如 "brainstorm"）
            knowledge_context: 知识上下文（如论文摘要、背景资料等）
            template: 流程模板对象（可选，P2/P3 使用）
            turn_strategy: 发言策略 ("round_robin" | "moderator_directed")
        """
        self.meeting_id = meeting_id
        self.topic = topic
        self.agents = agents
        self.judge = judge
        self.mode = mode
        self.knowledge_context = knowledge_context
        self.template = template
        self.turn_strategy = turn_strategy

        # 根据模板构建状态机
        if template and hasattr(template, 'phases') and template.phases:
            self.state_machine = MeetingStateMachine(
                template_phases=template.phases,
                template_transitions=template.phase_transitions,
            )
        else:
            self.state_machine = MeetingStateMachine()

        self.turn_manager = TurnManager(agents, strategy=turn_strategy)
        self.context_builder = ContextBuilder()
        self.diversity_engine = DiversityEngine()

        self.sequence_counter = 0
        self._seq_lock = asyncio.Lock()
        self.is_paused = False
        self.is_terminated = False
        self._skip_requested = False

        # 构建参与者名单
        self.participant_names = []
        for a in agents:
            role_val = a.role.value if hasattr(a.role, 'value') else str(a.role)
            self.participant_names.append(f"{a.name}({role_val})")

        # 每轮发言计数器
        self._phase_speak_count = 0

        # 主持人指定发言模式的额外状态
        self._is_moderator_turn = True  # 是否轮到主持人
        self._moderator_agent: BaseAgent | None = None
        if turn_strategy == "moderator_directed":
            for a in agents:
                role_val = a.role.value if hasattr(a.role, 'value') else str(a.role)
                if role_val == "moderator":
                    self._moderator_agent = a
                    break

        # WebSocket 通信回调函数
        self._on_message: Callable | None = None
        self._on_stream_chunk: Callable | None = None
        self._on_phase_change: Callable | None = None
        self._on_judge_evaluation: Callable | None = None
        self._on_meeting_ended: Callable | None = None
        self._on_agent_typing: Callable | None = None
        self._on_next_speaker: Callable | None = None

    def set_callbacks(
        self,
        on_message=None,
        on_stream_chunk=None,
        on_phase_change=None,
        on_judge_evaluation=None,
        on_meeting_ended=None,
        on_agent_typing=None,
        on_next_speaker=None,
    ) -> None:
        """
        设置回调函数（用于 WebSocket 通信）

        Args:
            on_message: 完整消息回调
            on_stream_chunk: 流式消息块回调
            on_phase_change: 阶段变更回调
            on_judge_evaluation: 评委评估回调
            on_meeting_ended: 会议结束回调
            on_agent_typing: 智能体正在输入回调
        """
        self._on_message = on_message
        self._on_stream_chunk = on_stream_chunk
        self._on_phase_change = on_phase_change
        self._on_judge_evaluation = on_judge_evaluation
        self._on_meeting_ended = on_meeting_ended
        self._on_agent_typing = on_agent_typing
        self._on_next_speaker = on_next_speaker

    def _get_current_phase_value(self) -> str:
        """获取当前阶段的字符串值（兼容枚举和字符串）"""
        cp = self.state_machine.current_phase
        return cp.value if hasattr(cp, 'value') else str(cp)

    def _get_current_round_num(self) -> int:
        """获取当前阶段的轮次数"""
        cp = self.state_machine.current_phase
        return self.state_machine.round_counts.get(cp, 0)

    def _get_speaker_role_value(self, speaker: BaseAgent) -> str:
        """获取 speaker 角色的字符串值"""
        return speaker.role.value if hasattr(speaker.role, 'value') else str(speaker.role)

    def _get_last_message_for_agent(self, agent_name: str) -> dict | None:
        """获取某个智能体最近一条消息"""
        for message in reversed(self.context_builder.all_messages):
            if message["agent_name"] == agent_name:
                return message
        return None

    def _parse_next_speaker(
        self,
        response: str,
        allowed_names: list[str] | None = None,
    ) -> str | None:
        """
        从主持人响应中解析下一位发言者

        支持格式:
        - [NEXT: xxx]
        - [下一位: xxx]

        Args:
            response: 主持人的响应文本

        Returns:
            匹配到的 agent 名称，如果解析失败则返回 None
        """
        # 正则匹配
        patterns = [
            r'\[NEXT:\s*(.+?)\]',
            r'\[下一位:\s*(.+?)\]',
        ]

        parsed_name = None
        for pattern in patterns:
            match = re.search(pattern, response)
            if match:
                parsed_name = match.group(1).strip()
                break

        if not parsed_name:
            return None

        # 从允许的 agent 名称列表中匹配
        agent_names = allowed_names or [
            a.name for a in self.agents if self._get_speaker_role_value(a) != "moderator"
        ]

        # 精确匹配
        for name in agent_names:
            if name == parsed_name:
                return name

        # 模糊匹配：检查 parsed_name 是否是某个 agent 名称的子串，或反过来
        for name in agent_names:
            if parsed_name in name or name in parsed_name:
                return name

        # 模糊匹配：忽略空格和大小写
        parsed_lower = parsed_name.lower().replace(" ", "")
        for name in agent_names:
            if name.lower().replace(" ", "") == parsed_lower:
                return name

        return None

    def _parse_phase_advance(self, response: str) -> bool:
        """判断主持人是否请求推进到下一阶段"""
        return bool(re.search(r"\[(ADVANCE|ADVANCE_PHASE|进入下一阶段|下一阶段)\]", response))

    def _parse_meeting_end(self, response: str) -> bool:
        """判断主持人是否宣布会议结束"""
        patterns = [
            r"\[(END|COMPLETE|FINISH)\]",
            r"讨论到此结束",
            r"本次.*讨论到此结束",
            r"讨论结束",
            r"本次结构化学术讨论到此结束",
            r"本次讨论的目标已圆满达成",
        ]
        return any(re.search(pattern, response) for pattern in patterns)

    def _get_all_non_moderator_names(self) -> list[str]:
        """获取所有非主持人参与者名称"""
        return [
            agent.name for agent in self.agents
            if self._get_speaker_role_value(agent) != "moderator"
        ]

    def _get_active_speakers_for_phase(self, phase_name: str | None = None) -> list[BaseAgent]:
        """获取某个阶段允许发言的非主持人智能体"""
        phase_config = (
            self.state_machine.get_current_config()
            if phase_name is None
            else self.state_machine.get_config_for_phase(phase_name)
        )
        return [
            agent for agent in self.turn_manager.get_active_agents(phase_config.active_roles)
            if self._get_speaker_role_value(agent) != "moderator"
        ]

    def _find_next_phase_for_speaker(self, speaker_name: str) -> str | None:
        """为指定发言者寻找一个可推进到的下一阶段"""
        for phase_name in self.state_machine.get_valid_next_phases():
            if phase_name == "completed":
                continue
            allowed_names = [agent.name for agent in self._get_active_speakers_for_phase(phase_name)]
            if speaker_name in allowed_names:
                return phase_name
        return None

    async def _notify_next_speaker(self, speaker_name: str, phase_name: str, reason: str) -> None:
        """通知前端当前真正排队的下一位发言者"""
        if not self._on_next_speaker:
            return

        speaker = self.turn_manager.get_agent_by_name(speaker_name)
        if not speaker:
            return

        await self._on_next_speaker(
            speaker.name,
            self._get_speaker_role_value(speaker),
            phase_name,
            reason,
        )

    async def _generate_speaker_response(
        self,
        speaker: BaseAgent,
        phase_config: Any,
        directive: str | None = None,
        retry_on_duplicate: bool = False,
    ) -> str | None:
        """
        生成某个 speaker 的响应（流式），返回完整文本

        Args:
            speaker: 发言的智能体
            phase_config: 当前阶段配置
            directive: 可选的主持指令

        Returns:
            完整响应文本，失败返回 None
        """
        speaker.set_participants(self.participant_names)

        # 如果是 CardBasedAgent 且有模板，设置阶段上下文
        if self.template and hasattr(speaker, 'set_phase_context'):
            current_phase_val = self._get_current_phase_value()
            # 从模板 phases 中找到当前阶段的 guidance
            guidance = ""
            scenario = getattr(self.template, 'description', '') or ""
            active_types = []
            active_speakers: list[str] = []
            if hasattr(self.template, 'phases') and self.template.phases:
                for p in self.template.phases:
                    if p.get("name") == current_phase_val:
                        if self._get_speaker_role_value(speaker) == "moderator":
                            guidance = p.get("moderator_guidance", "") or p.get("participant_guidance", "")
                        else:
                            guidance = p.get("participant_guidance", "") or p.get("moderator_guidance", "")
                        active_types = p.get("active_function_types", [])
                        active_speakers = [
                            agent.name
                            for agent in self.turn_manager.get_active_agents(active_types)
                            if self._get_speaker_role_value(agent) != "moderator"
                        ]
                        break
            speaker.set_phase_context(guidance, scenario, active_types, active_speakers)

        if self._on_agent_typing:
            await self._on_agent_typing(speaker.name, self._get_speaker_role_value(speaker))

        apply_asymmetry, visibility = (
            self.diversity_engine.should_apply_information_asymmetry(
                phase_config.diversity_mode
            )
        )
        context = self.context_builder.build_context(
            for_agent_name=speaker.name,
            phase=self._get_current_phase_value(),
            diversity_mode=phase_config.diversity_mode,
            visibility_ratio=visibility if apply_asymmetry else 1.0,
        )

        async with self._seq_lock:
            self.sequence_counter += 1
            current_seq = self.sequence_counter
        full_response = ""

        try:
            async for chunk in speaker.generate_response_stream(
                context=context,
                phase=self._get_current_phase_value(),
                round_num=self._get_current_round_num(),
                topic=self.topic,
                directive=directive,
            ):
                full_response += chunk
                if self._on_stream_chunk:
                    await self._on_stream_chunk(
                        speaker.name,
                        self._get_speaker_role_value(speaker),
                        chunk,
                        current_seq,
                    )

            last_message = self._get_last_message_for_agent(speaker.name)
            if (
                retry_on_duplicate
                and last_message
                and last_message.get("content", "").strip() == full_response.strip()
            ):
                logger.warning(
                    "会议 %s 中 %s 生成了与上一条完全重复的内容，正在重试一次",
                    self.meeting_id,
                    speaker.name,
                )
                stronger_directive = (
                    (directive + "\n" if directive else "")
                    + "注意：你刚才的输出与上一条发言完全重复。请不要重复上一条主持词，"
                      "必须基于当前阶段、最新一条他人发言和当前待发言名单，给出新的推进内容。"
                )
                return await self._generate_speaker_response(
                    speaker,
                    phase_config,
                    stronger_directive,
                    retry_on_duplicate=False,
                )

            if self._on_message:
                await self._on_message(
                    speaker.name,
                    self._get_speaker_role_value(speaker),
                    self._get_current_phase_value(),
                    full_response,
                    current_seq,
                    "discussion",
                )

            self.context_builder.add_message(
                agent_name=speaker.name,
                agent_role=self._get_speaker_role_value(speaker),
                content=full_response,
                phase=self._get_current_phase_value(),
                sequence=current_seq,
            )

            return full_response

        except Exception as e:
            logger.error(f"智能体 {speaker.name} 生成回复失败: {e}")
            return None

    async def run(self) -> None:
        """运行会议主循环"""
        logger.info(f"会议 {self.meeting_id} 开始，主题：{self.topic}")

        # 通知初始阶段变更
        if self._on_phase_change:
            await self._on_phase_change(
                None, self._get_current_phase_value(), "会议开始"
            )

        if self.turn_strategy == "moderator_directed" and self._moderator_agent:
            await self._run_moderator_directed()
        else:
            await self._run_round_robin()

        # 会议结束
        if self._on_meeting_ended:
            reason = "terminated" if self.is_terminated else "completed"
            await self._on_meeting_ended(reason, None)

        logger.info(f"会议 {self.meeting_id} 结束")

    async def _run_round_robin(self) -> None:
        """原有的轮询调度逻辑"""
        while not self.state_machine.is_completed() and not self.is_terminated:
            while self.is_paused:
                await asyncio.sleep(0.5)
                if self.is_terminated:
                    break
            if self.is_terminated:
                break

            if self._skip_requested:
                self._skip_requested = False
                self._phase_speak_count = 0
                await self._advance_phase()
                continue

            phase_config = self.state_machine.get_current_config()

            speaker = self.turn_manager.next_speaker(phase_config.active_roles)
            if not speaker:
                await self._advance_phase()
                continue

            recent = self.context_builder.get_recent_contents(8)
            directive = self.diversity_engine.get_intervention(
                self._get_speaker_role_value(speaker), phase_config.diversity_mode, recent
            )

            result = await self._generate_speaker_response(speaker, phase_config, directive)
            if result is None:
                continue

            active_count = len(
                self.turn_manager.get_active_agents(phase_config.active_roles)
            )
            self._phase_speak_count += 1
            if self._phase_speak_count >= active_count:
                self._phase_speak_count = 0
                self.state_machine.increment_round()

            if self.judge and self.state_machine.should_judge_evaluate():
                await self._run_judge_evaluation()

            if self.state_machine.must_advance():
                await self._advance_phase()

            await asyncio.sleep(0.5)

    async def _run_moderator_directed(self) -> None:
        """主持人指定发言顺序的调度逻辑"""
        moderator = self._moderator_agent
        if not moderator:
            # fallback
            await self._run_round_robin()
            return

        while not self.state_machine.is_completed() and not self.is_terminated:
            while self.is_paused:
                await asyncio.sleep(0.5)
                if self.is_terminated:
                    break
            if self.is_terminated:
                break

            if self._skip_requested:
                self._skip_requested = False
                self._phase_speak_count = 0
                self.turn_manager.reset_round()
                await self._advance_phase()
                continue

            phase_config = self.state_machine.get_current_config()

            if self._is_moderator_turn:
                # 主持人发言
                remaining = self.turn_manager.get_remaining_speakers(phase_config.active_roles)
                remaining_str = "、".join(remaining) if remaining else "（无）"
                can_advance = self.state_machine.can_advance()
                mod_directive = (
                    f"本轮还未发言且当前阶段允许发言的参与者: {remaining_str}。"
                    "你必须且只能从这份名单中选择下一位发言者，不能选择主持人自己，"
                    "也不能选择名单之外的人。"
                    f"当前阶段{'已经' if can_advance else '尚未'}满足推进到下一阶段的条件。"
                    "如果你认为现在应该进入下一阶段并点名下一阶段的发言者，请先输出 [ADVANCE]，再输出 [NEXT: 发言者姓名]。"
                    "如果你认为整个讨论已经完成，请输出 [END] 并明确宣布讨论结束。"
                )

                response = await self._generate_speaker_response(
                    moderator,
                    phase_config,
                    mod_directive,
                    retry_on_duplicate=True,
                )
                if response is None:
                    await asyncio.sleep(0.5)
                    continue

                requested_name = self._parse_next_speaker(response, self._get_all_non_moderator_names())
                advance_requested = self._parse_phase_advance(response)
                end_requested = self._parse_meeting_end(response)
                selected_name = None
                selected_phase = self._get_current_phase_value()
                selection_reason = "主持人已指定下一位发言者"

                if end_requested:
                    await self._complete_meeting("主持人宣布讨论结束")
                    continue

                if requested_name and requested_name in remaining:
                    selected_name = requested_name
                elif requested_name and can_advance:
                    target_phase = self._find_next_phase_for_speaker(requested_name)
                    if target_phase:
                        await self._advance_phase(target_phase)
                        phase_config = self.state_machine.get_current_config()
                        selected_phase = self._get_current_phase_value()
                        selected_name = requested_name
                        selection_reason = f"主持人请求推进到 {selected_phase} 后由其发言"
                elif advance_requested and can_advance:
                    target_candidates = [
                        phase_name
                        for phase_name in self.state_machine.get_valid_next_phases()
                        if phase_name != "completed"
                    ]
                    if target_candidates:
                        await self._advance_phase(target_candidates[0])
                        phase_config = self.state_machine.get_current_config()
                        selected_phase = self._get_current_phase_value()
                        new_remaining = self.turn_manager.get_remaining_speakers(phase_config.active_roles)
                        if new_remaining:
                            selected_name = new_remaining[0]
                            selection_reason = f"主持人请求推进到 {selected_phase}，系统已选定首位发言者"

                if selected_name:
                    self.turn_manager.set_next_speaker(selected_name)
                    await self._notify_next_speaker(selected_name, selected_phase, selection_reason)
                elif remaining:
                    fallback_name = remaining[0]
                    logger.warning(
                        "会议 %s 的主持人未给出有效下一位发言者，回退到 %s",
                        self.meeting_id,
                        fallback_name,
                    )
                    self.turn_manager.set_next_speaker(fallback_name)
                    await self._notify_next_speaker(
                        fallback_name,
                        self._get_current_phase_value(),
                        "主持人点名了当前阶段不允许发言的人，系统已回退到本阶段合规发言者",
                    )

                self._is_moderator_turn = False
            else:
                # 被指定者发言
                speaker = self.turn_manager.next_speaker(phase_config.active_roles)
                if not speaker:
                    await self._advance_phase()
                    continue

                # 多样性干预
                recent = self.context_builder.get_recent_contents(8)
                directive = self.diversity_engine.get_intervention(
                    self._get_speaker_role_value(speaker), phase_config.diversity_mode, recent
                )

                result = await self._generate_speaker_response(speaker, phase_config, directive)
                if result is not None:
                    self.turn_manager.mark_spoken(speaker.name)

                # 下一次回到主持人
                self._is_moderator_turn = True

                # 检查本轮是否完成
                if self.turn_manager.is_round_complete(phase_config.active_roles):
                    self.turn_manager.reset_round()
                    self.state_machine.increment_round()

                    if self.judge and self.state_machine.should_judge_evaluate():
                        await self._run_judge_evaluation()

                    if self.state_machine.must_advance():
                        await self._advance_phase()

            await asyncio.sleep(0.5)

    async def _run_judge_evaluation(self) -> None:
        """运行评委评估"""
        if not self.judge:
            return

        context = self.context_builder.build_context(
            for_agent_name=self.judge.name,
            phase=self._get_current_phase_value(),
        )

        try:
            response = await self.judge.generate_response(
                context=context,
                phase=self._get_current_phase_value(),
                round_num=self._get_current_round_num(),
                topic=self.topic,
            )

            # 尝试解析评委评估结果
            evaluation = self._parse_judge_response(response)

            if self._on_judge_evaluation:
                await self._on_judge_evaluation(evaluation)

            # 根据评委决策采取行动
            if evaluation.get("should_terminate_meeting"):
                self.is_terminated = True
            elif evaluation.get("should_advance_phase") and self.state_machine.can_advance():
                await self._advance_phase()

        except Exception as e:
            logger.error(f"评委评估失败: {e}")

    def _parse_judge_response(self, response: str) -> dict:
        """
        解析评委响应为结构化数据

        Args:
            response: 评委的原始响应文本

        Returns:
            包含评估结果的字典
        """
        try:
            # 尝试从响应中提取 JSON
            start = response.find("{")
            end = response.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(response[start:end])
        except json.JSONDecodeError:
            pass

        # 回退：返回默认评估结果
        return {
            "should_advance_phase": False,
            "should_terminate_meeting": False,
            "summary": response,
        }

    async def _advance_phase(self, target_phase=None) -> None:
        """推进到下一阶段"""
        old_phase = self.state_machine.current_phase
        new_phase = self.state_machine.advance_phase(target_phase)
        self.turn_manager.reset_for_phase()
        self._phase_speak_count = 0
        self._is_moderator_turn = True  # 新阶段从主持人开始

        old_val = old_phase.value if hasattr(old_phase, 'value') else str(old_phase)
        new_val = new_phase.value if hasattr(new_phase, 'value') else str(new_phase)

        if self._on_phase_change:
            await self._on_phase_change(
                old_val,
                new_val,
                f"从 {old_val} 进入 {new_val}",
            )

        # 同步阶段到数据库
        try:
            async with AsyncSessionLocal() as session:
                result = await session.execute(
                    select(Meeting).where(Meeting.id == self.meeting_id)
                )
                mtg = result.scalar_one_or_none()
                if mtg:
                    mtg.current_phase = new_val
                    await session.commit()
        except Exception as e:
            logger.error(f"同步阶段到数据库失败: {e}")

    async def _complete_meeting(self, message: str = "讨论完成") -> None:
        """将会议标记为完成并同步到前端/数据库"""
        old_phase = self.state_machine.current_phase
        old_val = old_phase.value if hasattr(old_phase, 'value') else str(old_phase)

        if getattr(self.state_machine, "_template_mode", False):
            self.state_machine.current_phase = "completed"
        else:
            self.state_machine.current_phase = MeetingPhase.COMPLETED

        self.turn_manager.reset_for_phase()
        self._phase_speak_count = 0
        self._is_moderator_turn = True

        if self._on_phase_change:
            await self._on_phase_change(old_val, "completed", message)

        try:
            async with AsyncSessionLocal() as session:
                result = await session.execute(
                    select(Meeting).where(Meeting.id == self.meeting_id)
                )
                mtg = result.scalar_one_or_none()
                if mtg:
                    mtg.current_phase = "completed"
                    await session.commit()
        except Exception as e:
            logger.error(f"同步完成状态到数据库失败: {e}")

    # 用户控制方法

    def pause(self) -> None:
        """暂停会议"""
        self.is_paused = True

    def resume(self) -> None:
        """恢复会议"""
        self.is_paused = False

    def terminate(self) -> None:
        """终止会议"""
        self.is_terminated = True

    def skip_phase(self) -> None:
        """跳过当前阶段 - 用户请求无条件生效"""
        self._skip_requested = True

    async def inject_user_message(self, content: str) -> None:
        """
        注入用户消息到上下文

        Args:
            content: 用户消息内容
        """
        async with self._seq_lock:
            self.sequence_counter += 1
            current_seq = self.sequence_counter
        self.context_builder.add_message(
            agent_name="用户",
            agent_role="human",
            content=content,
            phase=self._get_current_phase_value(),
            sequence=current_seq,
        )
        if self._on_message:
            await self._on_message(
                "用户",
                "human",
                self._get_current_phase_value(),
                content,
                current_seq,
                "user_injection",
            )
