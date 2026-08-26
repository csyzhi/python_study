import asyncio

# 协程函数
async def fetch(url, delay):
    await asyncio.sleep(delay)  # 模拟网络请求
    return f"{url} 完成"

async def main():
    results = await asyncio.gather(
        fetch("url1", 2),
        fetch("url2", 1),
        fetch("url3", 3),
    )
    print(results)  # ['url1 完成', 'url2 完成', 'url3 完成']

# 运行主函数
asyncio.run(main())