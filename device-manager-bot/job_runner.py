"""Start background scan/clean jobs with worker pool guards."""
from __future__ import annotations

import asyncio
import logging
from typing import Awaitable, Callable

import httpx
from telegram.ext import ContextTypes

from worker_pool import BusyError, WorkerPool

log = logging.getLogger("device-manager-bot")

HEAVY_TASKS_KEY = "heavy_tasks"
JOB_KINDS = frozenset({"clean", "search", "scan", "misc"})


def _tasks(context: ContextTypes.DEFAULT_TYPE) -> dict[str, asyncio.Task]:
    raw = context.chat_data.get(HEAVY_TASKS_KEY)
    if isinstance(raw, dict):
        return raw
    out: dict[str, asyncio.Task] = {}
    context.chat_data[HEAVY_TASKS_KEY] = out
    return out


def heavy_job_running(
    context: ContextTypes.DEFAULT_TYPE, job_kind: str | None = None
) -> bool:
    tasks = _tasks(context)
    if job_kind:
        t = tasks.get(job_kind)
        return isinstance(t, asyncio.Task) and not t.done()
    return any(
        isinstance(t, asyncio.Task) and not t.done() for t in tasks.values()
    )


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


def cancel_heavy_task(
    context: ContextTypes.DEFAULT_TYPE, job_kind: str | None = None
) -> bool:
    tasks = _tasks(context)
    cancelled = False
    if job_kind:
        t = tasks.get(job_kind)
        if isinstance(t, asyncio.Task) and not t.done():
            t.cancel()
            cancelled = True
        return cancelled
    for kind, t in list(tasks.items()):
        if isinstance(t, asyncio.Task) and not t.done():
            t.cancel()
            cancelled = True
    return cancelled


def spawn_heavy_job(
    context: ContextTypes.DEFAULT_TYPE,
    chat_id: int,
    status_msg,
    runner: Callable[[httpx.AsyncClient], Awaitable[None]],
    job_kind: str = "misc",
) -> None:
    if job_kind not in JOB_KINDS:
        job_kind = "misc"
    tasks = _tasks(context)
    if heavy_job_running(context, job_kind):
        async def busy_note() -> None:
            await _safe_notify(
                status_msg,
                chat_id,
                context,
                f"⚡ **{job_kind}** pehle se chal raha hai.\n"
                "`/cancel` · phir dubara.",
            )

        context.application.create_task(busy_note())
        return

    pool = _pool(context)

    async def wrapper() -> None:
        try:
            async with pool.heavy_job(chat_id, job_kind) as client:
                await runner(client)
        except asyncio.CancelledError:
            await _safe_notify(status_msg, chat_id, context, f"⏹ **{job_kind} cancelled**")
            raise
        except BusyError as e:
            await _safe_notify(status_msg, chat_id, context, str(e))
        except Exception as e:
            log.exception("heavy job %s", job_kind)
            await _safe_notify(status_msg, chat_id, context, f"Error: {e}")
        finally:
            tasks.pop(job_kind, None)

    task = context.application.create_task(wrapper())
    tasks[job_kind] = task