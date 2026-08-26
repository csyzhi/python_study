import asyncio

# 异常处理：两种方式捕获协程中的异常

async def risky_task():
    await asyncio.sleep(1)
    raise ValueError("出错了！")

async def main():
    # 方式 1：直接 try/except，适用于单个 await
    try:
        await risky_task()
    except ValueError as e:
        print(f"捕获到: {e}")

    # 方式 2：gather 的 return_exceptions=True
    # 异常不会抛出，而是作为结果返回，适合并发多个任务时不想中断
    results = await asyncio.gather(
        risky_task(),
        return_exceptions=True  # 异常不会抛出，而是作为结果返回
    )
    print(results)  # [ValueError('出错了！')]

asyncio.run(main())


# ============================================================
# 异常处理要点总结
# ============================================================

# 1. await risky_task() vs await gather(risky_task()) 的区别
#
#    返回值:
#    await risky_task()              → 直接拿到协程返回值，如 "data"
#    await gather(risky_task())      → 返回列表，如 ["data"]
#
#    异常处理:
#    await risky_task()              → 异常直接抛出，必须 try/except
#    await gather(..., return_exceptions=True) → 异常不抛出，作为列表元素返回
#
#    适用场景:
#    await risky_task()              → 单个协程
#    await gather(...)               → 多个协程并发，或需要 return_exceptions

# 2. 两种异常处理方式对比
#    方式 1: try/except
#    - 优点: 语法简单，和同步代码一致
#    - 缺点: 并发多个任务时，一个异常会中断所有
#
#    方式 2: gather(return_exceptions=True)
#    - 优点: 异常不会中断其他任务，全部跑完统一处理
#    - 缺点: 需要从结果列表中逐个检查是否是异常