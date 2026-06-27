"""Async helpers for running blocking I/O in a thread pool."""

import asyncio
from typing import Any, Callable, TypeVar

T = TypeVar("T")


async def run_sync(func: Callable[..., T], *args: Any) -> T:
    """Run a synchronous function in the default thread-pool executor.

    Replaces the repeated ``asyncio.get_event_loop().run_in_executor(None, …)``
    pattern throughout the codebase with a single, shorter call that also uses
    the non-deprecated ``get_running_loop``.
    """
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, func, *args)
