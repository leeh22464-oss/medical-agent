"""医学知识 Agent"""

from typing import AsyncIterator, Dict, Any

from app.agents.base import BaseAgent, SYSTEM_PROMPTS, build_health_info_context
from app.agents.llm_service import get_llm_service


class KnowledgeAgent(BaseAgent):
    """医学知识 Agent"""

    def __init__(self):
        super().__init__(
            name="知识问答助手",
            description="回答医学健康知识问题",
        )

    def get_system_prompt(self) -> str:
        return SYSTEM_PROMPTS["knowledge"]

    async def process(
        self,
        message: str,
        context: Dict[str, Any],
    ) -> AsyncIterator[Dict[str, Any]]:
        """
        处理知识问答请求
        
        Args:
            message: 用户的问题
            context: 上下文信息
        """
        rag_context = context.get("rag_context", "")
        
        # 构建系统提示词
        system_prompt = self.get_system_prompt().format(
            context=rag_context,
        )
        
        # 调用 LLM
        llm_service = get_llm_service()
        messages = [{"role": "user", "content": message}]
        
        async for chunk in llm_service.generate_stream(messages, system_prompt):
            yield {"type": "chunk", "content": chunk}
        
        yield {"type": "done"}

    def get_related_topics(self, topic: str) -> list:
        """
        获取相关主题
        
        Args:
            topic: 当前主题
            
        Returns:
            相关主题列表
        """
        # 简化实现
        related = {
            "感冒": ["流感", "发烧", "咳嗽", "免疫力"],
            "高血压": ["心血管", "饮食", "运动", "药物"],
            "糖尿病": ["血糖", "饮食", "并发症", "胰岛素"],
        }
        
        return related.get(topic, [])
