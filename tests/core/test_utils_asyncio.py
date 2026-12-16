import asyncio
import sys
from asyncio import Task
from contextvars import Context
from typing import Any
from unittest.mock import AsyncMock, patch

import pytest
from chanx.utils.asyncio import create_task, global_background_tasks, wrap_task


class TestAsyncUtils:
    """Test cases for custom asyncio utility functions."""

    def setup_method(self) -> None:
        # Clear global background tasks before each test
        global_background_tasks.clear()

    def teardown_method(self) -> None:
        # Clear global background tasks after each test
        global_background_tasks.clear()

    @pytest.mark.asyncio
    async def test_wrap_task_exception_handling(self) -> None:
        """Test exception handling in wrap_task."""

        # Create a coroutine that will raise an exception
        async def failing_coro() -> None:
            raise ValueError("Test exception")

        # Mock the logger to verify it's called
        with patch(
            "chanx.utils.asyncio.logger.aexception", new_callable=AsyncMock
        ) as mock_logger:
            # The exception should be re-raised
            with pytest.raises(ValueError):
                await wrap_task(failing_coro())

            # Verify logger was called with expected arguments
            mock_logger.assert_awaited_once()
            args, kwargs = mock_logger.await_args  # type: ignore[misc]
            assert args[0] == "Test exception"
            assert kwargs["reason"] == "Async task has error."

    @pytest.mark.asyncio
    async def test_create_task_with_global_background_tasks(self) -> None:
        """Test create_task using global background tasks."""

        # Create a simple coroutine
        async def sample_coro() -> str:
            return "result"

        # Call create_task without specifying background_tasks
        task = create_task(sample_coro())

        # Verify the task was added to global_background_tasks
        assert task in global_background_tasks

        # Wait for the task to complete
        result = await task

        # Verify the task was removed from global_background_tasks
        assert task not in global_background_tasks
        assert result == "result"

    @pytest.mark.asyncio
    async def test_create_task_with_custom_background_tasks(self) -> None:
        """Test create_task using custom background tasks set."""
        # Create a custom background tasks set
        custom_background_tasks: set[Task[Any]] = set()

        # Create a simple coroutine
        async def sample_coro() -> str:
            return "result"

        # Call create_task with custom background_tasks
        task = create_task(sample_coro(), background_tasks=custom_background_tasks)

        # Verify the task was added to custom_background_tasks
        assert task in custom_background_tasks
        assert task not in global_background_tasks

        # Wait for the task to complete
        result = await task

        # Verify the task was removed from custom_background_tasks
        assert task not in custom_background_tasks
        assert result == "result"

    @pytest.mark.asyncio
    async def test_create_task_with_name_and_context(self) -> None:
        """Test create_task with name and context parameters."""

        # Create a simple coroutine
        async def sample_coro() -> str:
            return "result"

        # Create a new context
        ctx = Context()

        # Call create_task with name and context
        task = create_task(sample_coro(), name="test_task", context=ctx)

        # Verify the task name
        assert task.get_name() == "test_task"

        # Wait for the task to complete and verify the result
        result = await task
        assert result == "result"

    @pytest.mark.asyncio
    async def test_create_task_eager_runs_to_first_suspension(self) -> None:
        """An eager task starts inside the call on Python 3.12+, and is tracked."""
        steps: list[str] = []

        async def coro() -> str:
            steps.append("started")
            await asyncio.sleep(0)
            steps.append("finished")
            return "done"

        task = create_task(coro(), eager=True)

        assert steps == (["started"] if sys.version_info >= (3, 12) else [])
        assert task in global_background_tasks
        assert await task == "done"
        assert steps == ["started", "finished"]

    @pytest.mark.asyncio
    async def test_create_task_eager_that_never_suspends(self) -> None:
        """An eager task that finishes at once still leaves the tracking set."""

        async def coro() -> str:
            return "done"

        task = create_task(coro(), eager=True)

        assert await task == "done"
        await asyncio.sleep(0)
        assert task not in global_background_tasks
