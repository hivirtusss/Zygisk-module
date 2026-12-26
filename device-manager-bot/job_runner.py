"""Start background scan/clean jobs with worker pool guards."""
from __future__ import annotations

import asyncio
import logging
from typing import Awaitable, Callable

import httpx
from telegram.ext import ContextTypes

from worker_pool import BusyError, WorkerPool

log = logging.getLogger("device-manager-bot")

HEAVY_TASK_KEY = "heavy_task"


def heavy_job_running(context: ContextTypes.DEFAULT_TYPE) -> bool:
    t = context.chat_data.get(HEAVY_TASK_KEY)
    return isinstance(t, asyncio.Task) and not t.done()


async def telegram_retry(coro_factory, attempts: int = 4):
    """Retry Telegram send on transient network errors."""
    delay = 0.6
    last: Exception | None = None
    for _ in range(attempts):
        try:
            return await coro_factory()
        except Exception as e:
            last = e
            name = type(e).__name__
            if "Network" not in name and "TimedOut" not in name and "ReadError" not in str(e):
                raise
            await asyncio.sleep(delay)
            delay = min(delay * 2, 5.0)
    if last:
        raise last


def _pool(context: ContextTypes.DEFAULT_TYPE) -> WorkerPool:
    return context.application.bot_data["pool"]


async def _safe_notify(status_msg, chat_id: int, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    try:
        if status_msg:
            await status_msg.edit_text(text, parse_mode="Markdown")
        else:
            await context.bot.send_message(chat_id, text, parse_mode="Markdown")
    except Exception:
        log.exception("notify failed")


def register_heavy_task(context: ContextTypes.DEFAULT_TYPE, task: asyncio.Task) -> None:
    old = context.chat_data.get(HEAVY_TASK_KEY)
    if isinstance(old, asyncio.Task) and not old.done():
        old.cancel()
    context.chat_data[HEAVY_TASK_KEY] = task


def cancel_heavy_task(context: ContextTypes.DEFAULT_TYPE) -> bool:
    t = context.chat_data.get(HEAVY_TASK_KEY)
    if isinstance(t, asyncio.Task) and not t.done():
        t.cancel()
        return True
    return False


def spawn_heavy_job(
    context: ContextTypes.DEFAULT_TYPE,
    chat_id: int,
    status_msg,
    runner: Callable[[httpx.AsyncClient], Awaitable[None]],
) -> None:
    if heavy_job_running(context):
        async def busy_note() -> None:
            await _safe_notify(
                status_msg,
                chat_id,
                context,
                "⚡ Ek hi waqt **ek job** (scan / clean / search).\n"
                "Pehle **`/cancel`**, phir naya command.",
            )

        context.application.create_task(busy_note())
        return

    pool = _pool(context)

    async def wrapper() -> None:
        try:
            async with pool.heavy_job(chat_id) as client:
                await runner(client)
        except asyncio.CancelledError:
            await _safe_notify(status_msg, chat_id, context, "⏹ **Cancelled**")
            raise
        except BusyError as e:
            await _safe_notify(status_msg, chat_id, context, str(e))
        except Exception as e:
            log.exception("heavy job")
            await _safe_notify(status_msg, chat_id, context, f"Error: {e}")
        finally:
            context.chat_data.pop(HEAVY_TASK_KEY, None)

    task = context.application.create_task(wrapper())
    context.chat_data[HEAVY_TASK_KEY] = task