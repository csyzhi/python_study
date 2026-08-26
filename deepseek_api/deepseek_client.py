"""
DeepSeek API 核心客户端（异步版本）
使用 AsyncOpenAI + async/await 实现协程调用
支持：普通调用、JSON Mode、流式输出
"""
import os
import json
from openai import AsyncOpenAI
from dotenv import load_dotenv

# 从脚本所在目录加载 .env 文件，避免 cwd 不同导致找不到
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))


class DeepSeekClient:
    """DeepSeek API 异步客户端，兼容 OpenAI SDK 格式"""

    def __init__(self):
        self.client = AsyncOpenAI(
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
        )
        self.model = "deepseek-chat"

    # ==================== 非流式调用 ====================

    async def chat(self, user_message: str, system_prompt: str = "You are a helpful assistant.") -> str:
        """普通对话，返回文本内容"""
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
        )
        return response.choices[0].message.content

    # ==================== JSON Mode ====================

    async def chat_json(self, user_message: str, system_prompt: str = "You are a helpful assistant.") -> dict:
        """
        JSON Mode 调用：强制模型返回合法 JSON
        - system_prompt 中必须包含 "json" 关键字
        - 返回解析后的 dict
        """
        if "json" not in system_prompt.lower():
            system_prompt += " Please respond in JSON format."

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            response_format={"type": "json_object"},
        )
        return json.loads(response.choices[0].message.content)

    # ==================== 流式输出 ====================

    async def chat_stream(self, user_message: str, system_prompt: str = "You are a helpful assistant."):
        """
        异步流式调用：逐块返回内容（异步生成器）
        用法：async for chunk in client.chat_stream(...): print(chunk, end="")
        """
        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            stream=True,
        )
        async for chunk in stream:
            if chunk.choices[0].delta.content is not None:
                yield chunk.choices[0].delta.content

    async def chat_stream_full(self, user_message: str, system_prompt: str = "You are a helpful assistant.") -> str:
        """异步流式调用，收集完整响应后返回"""
        full_response = ""
        async for text in self.chat_stream(user_message, system_prompt):
            full_response += text
        return full_response

    # ==================== JSON Mode + 流式输出 ====================

    async def chat_json_stream(
        self, user_message: str, system_prompt: str = "You are a helpful assistant."
    ):
        """
        JSON Mode + 异步流式输出：实时打印进度，最终返回解析后的 dict
        异步生成器：先 yield 文本块，最后 yield 解析后的 dict
        """
        if "json" not in system_prompt.lower():
            system_prompt += " Please respond in JSON format."

        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            response_format={"type": "json_object"},
            stream=True,
        )
        full_response = ""
        async for chunk in stream:
            if chunk.choices[0].delta.content is not None:
                text = chunk.choices[0].delta.content
                full_response += text
                yield text  # 实时输出文本块
        yield json.loads(full_response)  # 最后返回解析结果


# 全局单例
client = DeepSeekClient()