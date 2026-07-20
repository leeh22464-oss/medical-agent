"""健康生活方式 Agent"""

from typing import AsyncIterator, Dict, Any

from app.agents.base import BaseAgent, SYSTEM_PROMPTS, build_health_info_context
from app.agents.llm_service import get_llm_service


class LifestyleAgent(BaseAgent):
    """健康生活方式 Agent"""

    def __init__(self):
        super().__init__(
            name="健康生活助手",
            description="提供饮食、运动、作息等方面的健康建议",
        )

    def get_system_prompt(self) -> str:
        return SYSTEM_PROMPTS["lifestyle"]

    async def process(
        self,
        message: str,
        context: Dict[str, Any],
    ) -> AsyncIterator[Dict[str, Any]]:
        """
        处理健康生活咨询请求
        
        Args:
            message: 用户关于健康生活的问题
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

    def calculate_bmi(self, height_cm: float, weight_kg: float) -> Dict[str, Any]:
        """
        计算 BMI
        
        Args:
            height_cm: 身高（厘米）
            weight_kg: 体重（公斤）
            
        Returns:
            BMI 信息
        """
        height_m = height_cm / 100
        bmi = weight_kg / (height_m * height_m)
        
        if bmi < 18.5:
            category = "偏瘦"
            description = "建议适当增加营养摄入"
        elif bmi < 24:
            category = "正常"
            description = "继续保持健康的生活方式"
        elif bmi < 28:
            category = "偏胖"
            description = "建议适当控制饮食，增加运动"
        else:
            category = "肥胖"
            description = "建议咨询医生，制定科学的减重计划"
        
        return {
            "bmi": round(bmi, 1),
            "category": category,
            "description": description,
        }

    def suggest_exercise_plan(
        self,
        age: int,
        health_status: str = "good",
    ) -> Dict[str, Any]:
        """
        建议运动计划
        
        Args:
            age: 年龄
            health_status: 健康状况
            
        Returns:
            运动计划
        """
        if age < 18:
            return {
                "frequency": "每天 60 分钟",
                "type": "有氧运动 + 力量训练",
                "intensity": "中等强度",
                "notes": "应在成年人监护下进行",
            }
        elif age < 40:
            return {
                "frequency": "每周 3-5 次",
                "type": "有氧运动 + 力量训练 + 柔韧性训练",
                "intensity": "中等到高强度",
                "notes": "运动前做好热身",
            }
        elif age < 60:
            return {
                "frequency": "每周 3-4 次",
                "type": "有氧运动 + 轻度力量训练",
                "intensity": "中等强度",
                "notes": "注意运动损伤预防",
            }
        else:
            return {
                "frequency": "每周 3-4 次",
                "type": "散步 + 轻度有氧运动",
                "intensity": "低到中等强度",
                "notes": "避免剧烈运动，注意安全",
            }
