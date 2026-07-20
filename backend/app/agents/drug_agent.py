"""用药咨询 Agent"""

from typing import AsyncIterator, Dict, Any

from app.agents.base import BaseAgent, SYSTEM_PROMPTS, build_health_info_context
from app.agents.llm_service import get_llm_service


class DrugAgent(BaseAgent):
    """用药咨询 Agent"""

    def __init__(self):
        super().__init__(
            name="用药咨询助手",
            description="提供药物使用方法、注意事项和禁忌信息",
        )

    def get_system_prompt(self) -> str:
        return SYSTEM_PROMPTS["drug"]

    async def process(
        self,
        message: str,
        context: Dict[str, Any],
    ) -> AsyncIterator[Dict[str, Any]]:
        """
        处理用药咨询请求
        
        Args:
            message: 用户关于用药的问题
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

    def check_drug_interactions(
        self,
        drug_name: str,
        current_medications: list,
    ) -> list:
        """
        检查药物相互作用
        
        Args:
            drug_name: 药物名称
            current_medications: 当前用药列表
            
        Returns:
            相互作用列表
        """
        # 这是一个简化的实现
        # 实际应该从数据库或 API 查询
        interactions = []
        
        # 示例：某些常见药物相互作用
        common_interactions = {
            "华法林": ["阿司匹林", "布洛芬", "维生素K"],
            "地高辛": ["胺碘酮", "维拉帕米", "克拉霉素"],
            "他汀类": ["红霉素", "克拉霉素", "葡萄柚"],
        }
        
        return interactions
