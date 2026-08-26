import asyncio

# 模式 1：协程链式调用
# step1 和 step2 是串行执行，step2 依赖 step1 的结果
async def step1():
    await asyncio.sleep(1)
    return "数据1"

async def step2(data):
    await asyncio.sleep(1)
    return f"{data} → 数据2"

async def main():
    data = await step1()       # 等 step1 完成，拿到结果
    result = await step2(data) # 把 step1 的结果传给 step2
    print(result)  # 数据1 → 数据2

asyncio.run(main())