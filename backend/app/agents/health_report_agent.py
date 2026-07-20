"""体检报告解读 Agent"""

from typing import AsyncIterator, Dict, Any

from app.agents.base import BaseAgent, SYSTEM_PROMPTS, build_health_info_context
from app.agents.llm_service import get_llm_service


class HealthReportAgent(BaseAgent):
    """体检报告解读 Agent"""

    def __init__(self):
        super().__init__(
            name="报告解读助手",
            description="解读体检报告中的各项指标",
        )

    def get_system_prompt(self) -> str:
        return SYSTEM_PROMPTS["report"]

    async def process(
        self,
        message: str,
        context: Dict[str, Any],
    ) -> AsyncIterator[Dict[str, Any]]:
        """
        处理报告解读请求
        
        Args:
            message: 用户提供的报告内容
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

    def parse_report_indicators(self, report_content: str) -> Dict[str, Any]:
        """
        解析报告中的指标
        
        Args:
            report_content: 报告内容
            
        Returns:
            解析后的指标字典
        """
        # 简化实现
        # 实际应该使用更复杂的 NLP 解析
        indicators = {}
        return indicators

    def compare_with_normal(
        self,
        indicator_name: str,
        value: float,
        unit: str = "",
    ) -> Dict[str, Any]:
        """
        与正常范围比较
        
        Args:
            indicator_name: 指标名称
            value: 数值
            unit: 单位
            
        Returns:
            比较结果
        """
        # 简化实现
        # 实际应该从数据库获取各指标的正常范围
        normal_ranges = {
            "白细胞": (4, 10),
            "红细胞": (4, 5.5),
            "血红蛋白": (120, 160),
            "血小板": (100, 300),
            "空腹血糖": (3.9, 6.1),
            "总胆固醇": (0, 5.2),
            "甘油三酯": (0, 1.7),
        }
        
        if indicator_name in normal_ranges:
            low, high = normal_ranges[indicator_name]
            if value < low:
                status = "low"
                description = f"偏低（正常范围: {low}-{high}{unit}）"
            elif value > high:
                status = "high"
                description = f"偏高（正常范围: {low}-{high}{unit}）"
            else:
                status = "normal"
                description = f"正常（正常范围: {low}-{high}{unit}）"
        else:
            status = "unknown"
            description = "该指标暂无标准参考范围"
        
        return {
            "status": status,
            "description": description,
            "value": value,
            "unit": unit,
        }
