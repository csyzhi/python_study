"""
批量提问脚本（异步并发版本）
使用 asyncio.gather() 并发调用 DeepSeek API，大幅提升效率

与同步版本的区别：
- 同步版：5 个问题逐个串行，总耗时 = 5 × 单个请求时间
- 异步版：5 个问题并发发送，总耗时 ≈ 单个请求时间

使用方式：
    python batch_qa.py                    # 使用默认 questions.json
    python batch_qa.py my_questions.json  # 使用自定义问题文件
"""
import sys
import os
import json
import time
import asyncio
from datetime import datetime
from deepseek_client import client

# 脚本所在目录，确保相对路径始终基于脚本位置解析
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def load_questions(filepath: str = "questions.json") -> list[dict]:
    """加载问题列表"""
    # 如果传入的是相对路径，基于脚本目录解析
    if not os.path.isabs(filepath):
        filepath = os.path.join(SCRIPT_DIR, filepath)
    with open(filepath, "r", encoding="utf-8") as f:
        questions = json.load(f)
    return questions


async def ask_one(question_item: dict, index: int) -> dict:
    """
    向 DeepSeek 提问单个问题（JSON Mode，非流式，用于并发）
    返回结构化结果
    """
    q_id = question_item.get("id", index + 1)
    question = question_item["question"]

    system_prompt = (
        "You are a Python async I/O expert. "
        "Answer the question concisely in Chinese. "
        "Respond in JSON with keys: 'answer' (main answer), 'key_points' (list of 2-3 key points)."
    )

    try:
        result = await client.chat_json(question, system_prompt)
        return {
            "id": q_id,
            "question": question,
            "answer": result.get("answer", ""),
            "key_points": result.get("key_points", []),
            "raw_response": result,
        }
    except Exception as e:
        return {
            "id": q_id,
            "question": question,
            "answer": "",
            "key_points": [],
            "error": str(e),
        }


def save_results(results: list[dict], filepath: str = "results.json"):
    """保存结果到 JSON 文件"""
    if not os.path.isabs(filepath):
        filepath = os.path.join(SCRIPT_DIR, filepath)
    output = {
        "metadata": {
            "model": client.model,
            "total_questions": len(results),
            "generated_at": datetime.now().isoformat(),
        },
        "results": results,
    }
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print(f"\n结果已保存到 {filepath}")


async def main():
    questions_file = sys.argv[1] if len(sys.argv) > 1 else os.path.join(SCRIPT_DIR, "questions.json")

    print("=" * 60)
    print("DeepSeek 批量提问（异步并发）")
    print(f"模型: {client.model}")
    print(f"问题文件: {questions_file}")
    print("=" * 60)

    questions = load_questions(questions_file)
    total = len(questions)
    print(f"已加载 {total} 个问题，并发发送...\n")

    start_time = time.time()

    # ========== 核心：asyncio.gather() 并发执行所有请求 ==========
    # 所有请求同时发出，事件循环在等待网络 I/O 时自动切换协程
    tasks = [ask_one(q, i) for i, q in enumerate(questions, 1)]
    results = await asyncio.gather(*tasks)

    elapsed = time.time() - start_time

    # 按原始顺序输出结果（gather 保证返回顺序与传入顺序一致）
    for i, r in enumerate(results, 1):
        q_id = r["id"]
        if "error" in r:
            print(f"[{i}/{total}] 问题 {q_id}: {r['question']}")
            print(f"  [错误] {r['error']}")
        else:
            print(f"[{i}/{total}] 问题 {q_id}: {r['question']}")
            print(f"  回答: {r['answer']}")

    save_results(results)

    success_count = sum(1 for r in results if "error" not in r)
    print(f"\n完成！成功 {success_count}/{total}，耗时 {elapsed:.1f} 秒")


if __name__ == "__main__":
    asyncio.run(main())