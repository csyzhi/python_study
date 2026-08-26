"""
流式输出演示脚本（异步版本）
演示 DeepSeek API 异步流式输出，async for 逐块接收并实时打印
"""
import asyncio
from deepseek_client import client


async def demo_stream_basic():
    """演示异步流式输出：逐字打印，模拟打字机效果"""
    print("=" * 60)
    print("异步流式输出演示（逐字打印）")
    print("=" * 60)

    question = "请用三句话介绍 Python 异步编程的优势。"

    print(f"\n问题: {question}\n")
    print("DeepSeek 回答: ", end="", flush=True)

    async for chunk in client.chat_stream(question):
        print(chunk, end="", flush=True)

    print("\n")


async def demo_stream_vs_non_stream():
    """演示异步流式 vs 非流式的区别"""
    print("=" * 60)
    print("异步流式 vs 非流式对比")
    print("=" * 60)

    question = "用一句话解释什么是事件循环（event loop）。"

    # 非流式：await 等待全部完成后一次性返回
    result = await client.chat(question)
    print(f"\n非流式结果: {result}")

    # 流式：async for 逐块打印
    print("\n流式输出过程: ", end="", flush=True)
    async for chunk in client.chat_stream(question):
        print(chunk, end="", flush=True)
    print("\n")


async def demo_json_stream():
    """演示 JSON Mode + 异步流式输出"""
    print("=" * 60)
    print("JSON Mode + 异步流式输出演示")
    print("=" * 60)

    question = "列出 Python 中三个常用的 asyncio 函数并说明用途。"
    system_prompt = "Respond in JSON with key 'functions' as a list of objects with 'name' and 'purpose'."

    print(f"\n问题: {question}\n")
    print("流式输出过程: ", end="", flush=True)

    result = None
    async for item in client.chat_json_stream(question, system_prompt):
        if isinstance(item, str):
            print(item, end="", flush=True)
        else:
            result = item  # 最后的 dict

    print("\n\n解析后的 JSON:")
    print("-" * 40)
    if result and "functions" in result:
        for func in result["functions"]:
            print(f"  {func['name']}: {func['purpose']}")
    print("-" * 40)


async def main():
    await demo_stream_basic()
    await demo_stream_vs_non_stream()
    await demo_json_stream()


if __name__ == "__main__":
    asyncio.run(main())