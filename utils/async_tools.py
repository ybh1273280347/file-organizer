import asyncio
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from typing import Callable, List, Tuple


async def gather_with_limit(
    tasks: List, limit: int = 5, return_exceptions: bool = False
):
    """
    带并发限制的 asyncio.gather。
    """
    semaphore = asyncio.Semaphore(limit)

    async def run_task(task):
        async with semaphore:
            return await task

    return await asyncio.gather(
        *[run_task(task) for task in tasks], return_exceptions=return_exceptions
    )



async def run_in_threads(
    func: Callable, args_list: List[Tuple], max_workers: int = 4, **kwargs
):
    """
    在线程池中执行同步函数。
    """
    loop = asyncio.get_event_loop()
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        tasks = [loop.run_in_executor(executor, func, *args) for args in args_list]
        return await gather_with_limit(tasks, **kwargs)

