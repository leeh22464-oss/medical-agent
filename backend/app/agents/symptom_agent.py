"""症状分析 Agent"""

from typing import AsyncIterator, Dict, Any

from app.agents.base import BaseAgent, SYSTEM_PROMPTS, build_health_info_context
from app.agents.llm_service import get_llm_service


class SymptomAgent(BaseAgent):
    """症状分析 Agent"""

    def __init__(self):
        super().__init__(
            name="症状分析助手",
            description="分析用户描述的症状，提供可能的原因和就医建议",
        )

    def get_system_prompt(self) -> str:
        return SYSTEM_PROMPTS["symptom"]

    async def process(
        self,
        message: str,
        context: Dict[str, Any],
    ) -> AsyncIterator[Dict[str, Any]]:
        """
        处理症状分析请求
        
        Args:
            message: 用户描述的症状
            context: 上下文信息
        """
        health_profile = context.get("health_profile")
        rag_context = context.get("rag_context", "")
        
        # 构建系统提示词
        health_info = build_health_info_context(health_profile)
        system_prompt = self.get_system_prompt().format(
            health_info=health_info,
            context=rag_context,
        )
        
        # 调用 LLM
        llm_service = get_llm_service()
        messages = [{"role": "user", "content": message}]
        
        async for chunk in llm_service.generate_stream(messages, system_prompt):
            yield {"type": "chunk", "content": chunk}
        
        yield {"type": "done"}

    def analyze_urgency(self, message: str) -> str:
        """
        分析紧急程度
        
        Args:
            message: 用户消息
            
        Returns:
            紧急程度: normal, attention, urgent, emergency
        """
        emergency_keywords = ["急诊", "抢救", "休克", "大量出血", "呼吸困难", "昏迷", "意识丧失"]
        urgent_keywords = ["持续", "加重", "高烧", "剧痛", "无法忍受"]
        attention_keywords = ["几天", "反复", "多次"]
        
        msg_lower = message.lower()
        
        if any(k in msg_lower for k in emergency_keywords):
            return "emergency"
        if any(k in msg_lower for k in urgent_keywords):
            return "urgent"
        if any(k in msg_lower for k in attention_keywords):
            return "attention"
        
        return "normal"
