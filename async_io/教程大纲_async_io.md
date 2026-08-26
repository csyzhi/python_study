# Python asyncio 异步编程教程大纲

> 来源: [Real Python - Async IO in Python: A Complete Walkthrough](https://realpython.com/async-io-python/)
> 作者: Leodanis Pozo Ramos | 更新: 2025-07-30 | 阅读时间约 39 分钟

---

## 一、初识异步 I/O（A First Look at Async I/O）

### 1.1 并发模型对比
| 概念 | 英文 | 说明 |
|------|------|------|
| 并行 | Parallelism | 同时执行多个操作 |
| 多进程 | Multiprocessing | 利用多核 CPU 实现并行，适合 CPU 密集型 |
| 并发 | Concurrency | 多个任务交替执行，不一定是同时 |
| 多线程 | Threading | 多线程轮流执行任务，适合 I/O 密集型 |
| 异步 I/O | Async I/O | 单线程+单进程，通过协程实现协作式多任务 |

### 1.2 异步 I/O 的核心思想（国际象棋比喻）
- 同步版本：一位大师一局一局地下，24 局要 12 小时
- 异步版本：大师在 24 张桌子间轮转，趁对手思考时去下一桌，只要 1 小时
- **关键：在等待 I/O 的时候，把控制权交出去，让其他任务运行**

### 1.3 异步编程并不简单
- 涉及回调、协程、事件、传输协议、Future 等概念
- 但 `asyncio` 已成熟，API 稳定，文档完善

---

## 二、Python 的 asyncio（Async I/O in Python With asyncio）

### 2.1 协程与协程函数（Coroutines）
- **协程（coroutine）**：可以暂停和恢复执行的对象
- **协程函数（coroutine function）**：用 `async def` 定义的函数
- 调用协程函数返回协程对象，不会立即执行

示例对比：
- 同步版本：`time.sleep(1)` → 阻塞，6 秒
- 异步版本：`await asyncio.sleep(1)` → 非阻塞，2 秒

### 2.2 `async` 和 `await` 关键字
- `async def`：定义协程函数或异步生成器
- `async with` / `async for`：异步上下文管理器和异步迭代
- `await`：暂停当前协程，把控制权交还给事件循环

```python
async def g():
    result = await f()  # 暂停 g()，等 f() 返回后再继续
    return result
```

### 2.3 事件循环（Event Loop）
- 核心概念：`asyncio.run()` 创建事件循环并运行协程
- 事件循环负责调度所有协程的执行
- 类似一个"调度器"，不断检查哪些协程可以继续执行

### 2.4 asyncio REPL
- 可以在交互式环境中直接 `await` 协程

---

## 三、常见异步编程模式（Common Async I/O Programming Patterns）

### 3.1 协程链式调用（Coroutine Chaining）
- 一个协程调用另一个协程，形成调用链
- 使用 `await` 串联多个异步操作

### 3.2 协程与队列（Queue Integration）
- 使用 `asyncio.Queue` 在协程之间传递数据
- 生产者-消费者模式

---

## 四、其他 asyncio 特性（Other Async I/O Features）

### 4.1 异步迭代器、循环和推导式
- `async for`：异步迭代
- 异步列表推导式：`[x async for x in async_gen()]`

### 4.2 `async with` 语句
- 异步上下文管理器
- 用于需要异步 setup/teardown 的场景

### 4.3 其他 asyncio 工具
- `asyncio.gather()`：并发运行多个协程
- `asyncio.create_task()`：创建任务
- `asyncio.wait()`：等待多个任务完成
- `asyncio.as_completed()`：按完成顺序处理

### 4.4 异步异常处理
- 协程中的异常不会自动传播
- 需要使用 `try/except` 或 `Task.exception()` 捕获

---

## 五、异步 I/O 的应用场景（Async I/O in Context）

### 5.1 什么时候用异步 I/O
- 适合 **I/O 密集型** 任务（网络请求、文件读写、数据库查询）
- 大量并发连接时，异步 I/O 通常优于多线程
- 不适合 CPU 密集型任务（用多进程）

### 5.2 支持异步的库
- `aiohttp`：异步 HTTP 客户端/服务端
- `httpx`：支持异步的 HTTP 客户端
- `asyncpg`：异步 PostgreSQL 驱动
- `aiomysql`：异步 MySQL 驱动
- `aiofiles`：异步文件操作
- FastAPI：异步 Web 框架

---

## 六、总结
- `asyncio` 是 Python 实现单线程并发的框架
- 核心三要素：协程（coroutine）、事件循环（event loop）、`await`
- 对于 I/O 密集型任务，异步 I/O 可以显著提升性能
- 不需要多线程/多进程的额外开销

---

## 七、FAQ（常见问题）
文章末尾包含常见问题解答，涵盖了初学者的典型疑问。