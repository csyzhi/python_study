"""
JSON Mode 演示脚本（异步版本）
演示 DeepSeek API 如何返回结构化 JSON 数据
"""
import asyncio
from deepseek_client import client


async def demo_json_mode():
    """演示 JSON Mode：让模型返回结构化 JSON"""
    print("=" * 60)
    print("JSON Mode 演示")
    print("=" * 60)

    question = "用一句话解释什么是 Python 协程？"
    system_prompt = "You are a Python expert. Always respond in JSON format with keys: 'answer' and 'explanation'."

    print(f"\n问题: {question}\n")
    print("等待 DeepSeek 响应...\n")

    result = await client.chat_json(question, system_prompt)

    print("返回的结构化 JSON:")
    print("-" * 40)
    print(f"  答案: {result.get('answer', 'N/A')}")
    print(f"  解释: {result.get('explanation', 'N/A')}")
    print("-" * 40)
    print(f"\n原始 JSON: {result}")


async def demo_json_mode_batch():
    """演示 JSON Mode 批量提取结构化信息"""
    print("\n" + "=" * 60)
    print("JSON Mode 批量提取演示")
    print("=" * 60)

    text = "Python 3.12 发布了新的类型注解语法，asyncio 也新增了 TaskGroup 功能。"

    system_prompt = (
        "Extract key information from the text. "
        "Respond in JSON with keys: 'python_version', 'features', 'summary'. "
        "Use Chinese for content."
    )

    print(f"\n待分析文本: {text}\n")
    print("等待 DeepSeek 响应...\n")

    result = await client.chat_json(text, system_prompt)

    print("提取的结构化信息:")
    print("-" * 40)
    for key, value in result.items():
        print(f"  {key}: {value}")
    print("-" * 40)


async def main():
    await demo_json_mode()
    await demo_json_mode_batch()


if __name__ == "__main__":
    asyncio.run(main())