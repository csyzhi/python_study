import asyncio

# 模式 2：生产者-消费者（Queue）
# producer 和 consumer 并发运行，通过 Queue 传递数据
# consumer 是后台任务（create_task），会一直运行直到 producer 结束

async def producer(queue):
    for i in range(5):
        print(f"生产: 任务{i}")
        await queue.put(f"任务{i}")
        await asyncio.sleep(0.5)

async def consumer(queue):
    while True:
        item = await queue.get()
        print(f"处理: {item}")
        queue.task_done()

async def main():
    queue = asyncio.Queue()
    asyncio.create_task(consumer(queue))  # 后台任务，不等待
    await producer(queue)                 # 等待 producer 完成

asyncio.run(main())


# ============================================================
# 生产者-消费者模式要点总结
# ============================================================

# 1. 为什么 consumer 用 create_task 而不是 gather
#    - consumer 是 while True 死循环，永远不会返回
#    - gather 必须等所有协程完成才返回 → 永远等不到 → 死锁
#    - create_task 只是"点火启动"，立即返回，不等它完成

# 2. 为什么必须先 create_task(consumer) 再 await producer
#    正确: create_task(consumer) → await producer
#    错误: await producer → create_task(consumer)
#    原因: consumer 必须在 producer 开始生产之前就绪，才能"边生产边消费"
#    如果队列设了 maxsize，producer 放满后 put() 阻塞，consumer 还没创建 → 死锁

# 3. create_task 不是守护线程
#    - create_task 是把协程交给事件循环调度，不等于"守护"
#    - 可以随时 await task 来等待它完成
#    - 类比: 派工人出去干活，可以先忙别的，也可以回头等他干完

# 4. await queue.put() 和 await asyncio.sleep() 都是让出给事件循环
#    - await queue.put(x) → 数据放进队列，让出控制权，consumer 被唤醒取走数据
#    - await asyncio.sleep(n) → 纯等待 n 秒，让出控制权
#    - 让出的对象永远是事件循环，不是队列。队列只是数据通道，不做调度

# 5. 没有 consumer 会怎样
#    - asyncio.Queue() 无容量限制 → put() 永不阻塞，数据堆积在队列里，程序照常结束
#    - asyncio.Queue(maxsize=n) → 放满 n 个后 put() 阻塞，没有 consumer 取走 → 死锁