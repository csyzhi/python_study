import asyncio
import time

# 同步版本
def count_sync():
    print("One")
    time.sleep(1)
    print("Two")
    time.sleep(1)

def main_sync():
    for _ in range(3):
        count_sync()

start = time.perf_counter()
main_sync()
print(f"同步: {time.perf_counter() - start:.2f} 秒")  # 约 6 秒

# 异步版本
async def count_async():
    print("One")
    await asyncio.sleep(1)   # 注意：这里用 await，把控制权交出去
    print("Two")
    await asyncio.sleep(1)

async def count_async_b():
    print("One")
    time.sleep(1)
    print("Two")

async def main_async():
    await asyncio.gather(count_async(), count_async(), count_async_b())

start = time.perf_counter()
asyncio.run(main_async())
print(f"异步: {time.perf_counter() - start:.2f} 秒")  # 约 2 秒（不是 1 秒，因为 count_async_b 阻塞了线程）

# ============================================================
# 异步核心要点总结
# ============================================================

# 1. 协程切换的条件：只有 await
#    - await 某个可等待对象 → 当前协程让出，事件循环调度下一个协程
#    - 没有 await → 协程不会让出，一直霸占 CPU
#    - time.sleep() 是阻塞，不是 await，会卡死整个线程和事件循环

# 2. gather 的行为
#    - 顺序启动协程：① 开始 → 遇到 await 让出 → ② 开始 → 遇到 await 让出 → ...
#    - 同时等待：所有协程的 await 同时计时，等最慢的那个完成
#    - 可以混入不同的协程函数，只要都是协程就行
#    - 不能混入普通函数（会报错），也不能混入 time.sleep（会阻塞）

# 3. count_async_b 的问题
#    - async def 只是声明"可以异步"，但里面用了 time.sleep() 没有 await
#    - 它是个"披着协程皮的阻塞函数"，会卡住整个事件循环
#    - 其他协程的 sleep 到期了也进不来，等 count_async_b 的 time.sleep 结束才能恢复

# 4. 协程被事件循环调度的 3 种场景
#    ① 首次调度：协程刚创建，排进就绪队列，等待事件循环取出
#    ② await 完成：被 await 的事情完成（sleep 到期、网络响应回来），协程回到就绪队列
#    ③ 上一个协程结束：事件循环自动从就绪队列取下一个协程执行
#
#    协程调度流程图：
#
#                    ┌──────────────────────────┐
#                    │     事件循环就绪队列       │
#                    │  [a, b, c, ...]          │
#                    └──────────┬───────────────┘
#                               │ 取出一个协程
#                               ▼
#                    ┌──────────────────┐
#                    │  协程开始执行      │
#                    └──────┬───────────┘
#                           │
#              ┌────────────┼────────────┐
#              ▼            ▼            ▼
#         遇到 await    运行完毕      遇到阻塞
#         (让出挂起)   (完成退出)    (time.sleep)
#              │            │            │
#              ▼            ▼            ▼
#        等待完成事件   不回到队列    卡住线程
#              │                         │
#              ▼                         ▼
#        完成事件触发              阻塞结束→继续运行
#              │                    直到完成退出
#              ▼
#        放回就绪队列
#              │
#              └──────→ 回到顶部

# 5. 阻塞 vs 让出
#    await asyncio.sleep(1)  → 只卡当前协程，事件循环继续调度其他协程
#    time.sleep(1)           → 卡住整个线程，事件循环也停摆，所有协程动弹不得
#    比喻：await = 排队时说"我去上厕所，你先办"；time.sleep = 在窗口前睡着了，后面全堵死

# 6. 协程不是线程
#    - 单线程执行，不是多线程
#    - 切换是协程主动让出（协作式），不是操作系统抢占式
#    - 一个协程出问题（没有 await 的阻塞），所有协程一起受影响

# 7. 防止卡死的方法
#    - 用 asyncio.wait_for(..., timeout=n) 设置超时
#    - 同步阻塞函数用 asyncio.to_thread() 扔到线程里跑
#    - 永远在 async def 里用 await 版本的 I/O 操作