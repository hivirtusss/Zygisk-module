"""Start background scan/clean jobs with worker pool guards."""
from __future__ import annotations

import logging
from typing import Awaitable, Callable

import httpx
from telegram.ext import ContextTypes

from worker_pool import BusyError, WorkerPool

log = logging.getLogger("device-manager-bot")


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


def spawn_heavy_job(
    context: ContextTypes.DEFAULT_TYPE,
    chat_id: int,
    status_msg,
    runner: Callable[[httpx.AsyncClient], Awaitable[None]],
) -> None:
    pool = _pool(context)

    async def wrapper() -> None:
        try:
            async with pool.heavy_job(chat_id) as client:
                await runner(client)
        except BusyError as e:
            await _safe_notify(status_msg, chat_id, context, str(e))
        except Exception as e:
            log.exception("heavy job")
            await _safe_notify(status_msg, chat_id, context, f"Error: {e}")

    context.application.create_task(wrapper())