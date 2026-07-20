"""Agent 编排器"""

from typing import AsyncIterator, Dict, Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.intent_parser import IntentParser
from app.agents.symptom_agent import SymptomAgent
from app.agents.drug_agent import DrugAgent
from app.agents.health_report_agent import HealthReportAgent
from app.agents.lifestyle_agent import LifestyleAgent
from app.agents.knowledge_agent import KnowledgeAgent
from app.rag.retriever import get_medical_rag


class AgentOrchestrator:
    """Agent 编排器"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.intent_parser = IntentParser()
        self.rag = get_medical_rag()
        
        # 初始化各类型 Agent
        self.agents = {
            "symptom": SymptomAgent(),
            "drug": DrugAgent(),
            "report": HealthReportAgent(),
            "lifestyle": LifestyleAgent(),
            "knowledge": KnowledgeAgent(),
        }

    async def chat(
        self,
        user_id: int,
        message: str,
        conversation_id: int,
        consultation_type: str = "knowledge",
        health_profile: Optional[Dict[str, Any]] = None,
    ) -> AsyncIterator[Dict[str, Any]]:
        """
        处理对话请求
        
        Args:
            user_id: 用户 ID
            message: 用户消息
            conversation_id: 对话 ID
            consultation_type: 咨询类型
            health_profile: 用户健康档案
            
        Yields:
            处理结果
        """
        try:
            # 1. 意图分类（如果未指定）
            if not consultation_type or consultation_type == "knowledge":
                consultation_type = self.intent_parser.classify_intent(message)
            
            # 2. RAG 检索
            rag_result = await self.rag.search(
                query=message,
                consultation_type=consultation_type,
            )
            
            # 3. 构建上下文
            context = {
                "user_id": user_id,
                "conversation_id": conversation_id,
                "consultation_type": consultation_type,
                "health_profile": health_profile,
                "rag_context": rag_result.get("context", ""),
                "sources": rag_result.get("sources", []),
            }
            
            # 4. 选择 Agent
            agent = self.agents.get(consultation_type, self.agents["knowledge"])
            
            # 5. 处理并流式返回
            full_response = ""
            async for result in agent.process(message, context):
                if result.get("type") == "chunk":
                    content = result.get("content", "")
                    full_response += content
                    yield result
                elif result.get("type") == "done":
                    yield {"type": "sources", "sources": context["sources"]}
                    yield {"type": "done", "content": full_response}
            
        except Exception as e:
            yield {"type": "error", "error": f"处理请求时发生错误: {str(e)}"}

    async def get_consultation_suggestions(self, message: str) -> list:
        """
        获取咨询建议
        
        Args:
            message: 用户消息
            
        Returns:
            建议列表
        """
        intent = self.intent_parser.classify_intent(message)
        
        suggestions = {
            "symptom": [
                "您可以选择【症状分析】，我会帮您分析可能的原因",
                "建议您详细描述症状：部位、持续时间、伴随症状等",
            ],
            "drug": [
                "您可以选择【用药咨询】，我会提供药物使用指导",
                "请告诉我您想了解的药物名称",
            ],
            "report": [
                "您可以选择【报告解读】，我会帮您解读体检指标",
                "请上传或描述您的体检报告内容",
            ],
            "lifestyle": [
                "您可以选择【健康生活】，我会提供个性化建议",
                "请告诉我您的具体目标（如减肥、增肌等）",
            ],
            "knowledge": [
                "您可以询问任何医学健康相关问题",
                "我会尽力为您提供准确的科普信息",
            ],
        }
        
        return suggestions.get(intent, suggestions["knowledge"])

    def route_to_agent(self, consultation_type: str) -> BaseAgent:
        """
        根据类型路由到对应 Agent
        
        Args:
            consultation_type: 咨询类型
            
        Returns:
            对应的 Agent 实例
        """
        return self.agents.get(consultation_type, self.agents["knowledge"])


# 导出 BaseAgent 用于类型注解
from app.agents.base import BaseAgent
