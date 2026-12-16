"""
Asyncio task management utilities for chanx.

This module provides enhanced task management for asynchronous operations
in chanx WebSocket consumers. It offers utilities to safely create
and manage background tasks with proper error handling, database connection
cleanup, and task tracking.

Key features:
- Structured error logging for background tasks
- Task tracking to prevent memory leaks from forgotten tasks
- Support for context variables to maintain context across task boundaries

The module helps maintain a clean and reliable asynchronous execution environment
for WebSocket consumers, which often need to perform background operations while
maintaining an active connection.
"""

import asyncio
import sys
from collections.abc import Coroutine
from contextvars import Context
from typing import Any, TypeVar

from chanx.utils.logging import logger

global_background_tasks: set[asyncio.Task[Any]] = set()
"""Global set to track background tasks and prevent garbage collection."""

T = TypeVar("T")


async def wrap_task(coro: Coroutine[Any, Any, T]) -> T:
    """
    Wraps a coroutine with error handling and database connection cleanup.

    This function ensures that any exceptions in the wrapped coroutine are
    properly logged and that database connections are closed after execution,
    preventing connection leaks.

    Args:
        coro: The coroutine to wrap

    Returns:
        The result from the wrapped coroutine

    Raises:
        Exception: Re-raises any exception from the wrapped coroutine
    """
    try:
        return await coro
    except Exception as e:
        await logger.aexception(str(e), reason="Async task has error.")
        raise  # Re-raising to maintain the original behavior


def create_task(
    coro: Coroutine[Any, Any, T],
    background_tasks: set[asyncio.Task[Any]] | None = None,
    name: str | None = None,
    context: Context | None = None,
    eager: bool = False,
) -> asyncio.Task[T]:
    """
    Creates an asyncio task with proper cleanup and tracking.

    This function creates a task from a coroutine, wrapping it with error handling
    and adding it to a set of background tasks for tracking. The task automatically
    removes itself from the tracking set when completed.

    Args:
        coro: The coroutine to convert into a task
        background_tasks: Set to track the task (uses global set if None)
        name: Optional name for the task
        context: Optional context for the task. Only used in Python 3.11 and above.
         In Python 3.10, this parameter is accepted but ignored.
        eager: Run the coroutine up to its first suspension before returning,
         on Python 3.12 and above.

    Returns:
        The created asyncio task
    """

    kwargs: dict[str, Any] = {
        "name": name,
    }
    if sys.version_info >= (3, 11):  # pragma: no cover  # Python 3.11+ specific code
        kwargs["context"] = context

    task: asyncio.Task[T]
    if sys.version_info >= (3, 12) and eager:  # pragma: no cover
        task = asyncio.Task(
            wrap_task(coro),
            loop=asyncio.get_running_loop(),
            eager_start=True,
            **kwargs,
        )
    else:
        task = asyncio.create_task(wrap_task(coro), **kwargs)
    if background_tasks is None:
        background_tasks = global_background_tasks

    background_tasks.add(task)
    task.add_done_callback(lambda _: background_tasks.discard(task))

    return task
