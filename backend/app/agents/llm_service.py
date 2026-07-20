"""LLM 服务"""

import json
from typing import AsyncIterator, Dict, Any, Optional, List

from app.core.config import settings


class LLMService:
    """大语言模型服务"""

    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        self._client = None

    def _get_client(self):
        """获取 LLM 客户端"""
        if self.provider == "openai":
            if self._client is None:
                import openai
                self._client = openai.OpenAI(
                    api_key=settings.OPENAI_API_KEY,
                    base_url=settings.OPENAI_BASE_URL,
                )
            return self._client
        elif self.provider == "qwen":
            if self._client is None:
                import openai
                self._client = openai.OpenAI(
                    api_key=settings.DASHSCOPE_API_KEY,
                    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
                )
            return self._client
        else:
            raise ValueError(f"Unknown LLM provider: {self.provider}")

    def get_model_name(self) -> str:
        """获取模型名称"""
        if self.provider == "openai":
            return settings.OPENAI_MODEL
        elif self.provider == "qwen":
            return settings.DASHSCOPE_MODEL
        return "gpt-4"

    async def generate_stream(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> AsyncIterator[str]:
        """
        流式生成回复
        
        Args:
            messages: 消息列表
            system_prompt: 系统提示词
            temperature: 温度参数
            max_tokens: 最大 token 数
            
        Yields:
            生成的文本块
        """
        client = self._get_client()
        model = self.get_model_name()
        
        # 构建完整的消息列表
        full_messages = []
        if system_prompt:
            full_messages.append({"role": "system", "content": system_prompt})
        full_messages.extend(messages)
        
        try:
            # 使用流式 API
            stream = client.chat.completions.create(
                model=model,
                messages=full_messages,
                stream=True,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            
            for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
                    
        except Exception as e:
            # 如果 API 调用失败，回退到模拟流式输出
            yield from self._generate_mock_stream(
                messages[-1]["content"] if messages else "",
                system_prompt or ""
            )

    async def generate(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        """
        非流式生成回复
        
        Args:
            messages: 消息列表
            system_prompt: 系统提示词
            temperature: 温度参数
            max_tokens: 最大 token 数
            
        Returns:
            生成的完整文本
        """
        full_response = ""
        async for chunk in self.generate_stream(messages, system_prompt, temperature, max_tokens):
            full_response += chunk
        return full_response

    async def _generate_mock_stream(
        self,
        user_message: str,
        system_prompt: str,
    ) -> AsyncIterator[str]:
        """
        生成模拟流式输出（用于测试）
        
        Args:
            user_message: 用户消息
            system_prompt: 系统提示词
            
        Yields:
            模拟的文本块
        """
        mock_response = self._get_mock_response(user_message)
        
        # 模拟打字机效果
        for char in mock_response:
            yield char
            import asyncio
            await asyncio.sleep(0.01)  # 10ms 延迟模拟打字

    def _get_mock_response(self, user_message: str) -> str:
        """获取模拟回复"""
        return f"""感谢您的咨询。关于您提到的"_{user_message[:30]}..."，我需要了解更多详细信息才能给出准确的分析。

请提供以下信息：
1. 具体症状表现
2. 症状持续时间
3. 是否有其他伴随症状
4. 您的基本健康状况（如有过敏史、慢性病等）

⚠️ **免责声明**：本回答仅供参考，不能替代专业医生的诊断。如症状持续或加重，请及时就医。"""


# 全局单例
_llm_service: Optional[LLMService] = None


def get_llm_service() -> LLMService:
    """获取 LLM 服务单例"""
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service
