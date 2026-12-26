"""Shared HTTP pool + concurrency limits for multi-user bot load."""
from __future__ import annotations

import asyncio
import os
from contextlib import asynccontextmanager
from typing import AsyncIterator

import httpx

PANEL_CONCURRENCY = int(os.getenv("WORKER_PANEL_CONCURRENCY", "500"))
MAX_PARALLEL_CHATS = int(os.getenv("MAX_PARALLEL_CHATS", "10"))
HTTP_TIMEOUT = float(os.getenv("HTTP_TIMEOUT_SEC", "18"))
HTTP_MAX_CONNECTIONS = int(os.getenv("HTTP_MAX_CONNECTIONS", "1000"))
DEVICE_PATCH_CONCURRENCY = int(os.getenv("DEVICE_PATCH_CONCURRENCY", "200"))
JOB_SLOT_WAIT_SEC = float(os.getenv("JOB_SLOT_WAIT_SEC", "45"))


class BusyError(Exception):
    pass


class WorkerPool:
    def __init__(self) -> None:
        self.panel_sem = asyncio.Semaphore(PANEL_CONCURRENCY)
        self.chat_slots = asyncio.Semaphore(MAX_PARALLEL_CHATS)
        self._chat_locks: dict[tuple[int, str], asyncio.Lock] = {}
        self.client: httpx.AsyncClient | None = None

    async def start(self) -> None:
        limits = httpx.Limits(
            max_connections=HTTP_MAX_CONNECTIONS,
            max_keepalive_connections=min(HTTP_MAX_CONNECTIONS, 150),
        )
        timeout = httpx.Timeout(HTTP_TIMEOUT, connect=5.0)
        self.client = httpx.AsyncClient(timeout=timeout, limits=limits)

    async def stop(self) -> None:
        if self.client:
            await self.client.aclose()
            self.client = None

    def _lock_for(self, chat_id: int, job_kind: str) -> asyncio.Lock:
        key = (chat_id, job_kind)
        if key not in self._chat_locks:
            self._chat_locks[key] = asyncio.Lock()
        return self._chat_locks[key]

    @asynccontextmanager
    async def heavy_job(
        self, chat_id: int, job_kind: str = "misc"
    ) -> AsyncIterator[httpx.AsyncClient]:
        """Per-kind lock: clean / search / scan alag chal sakte hain."""
        if self.client is None:
            raise RuntimeError("WorkerPool not started")

        try:
            await asyncio.wait_for(self.chat_slots.acquire(), timeout=JOB_SLOT_WAIT_SEC)
        except asyncio.TimeoutError as e:
            raise BusyError(
                f"⏳ Abhi **{MAX_PARALLEL_CHATS}/10 users** busy (clean/search/scan).\n"
                "**30–60 sec** wait karke dubara try karo — stuck nahi, queue hai."
            ) from e

        chat_lock = self._lock_for(chat_id, job_kind)
        if chat_lock.locked():
            self.chat_slots.release()
            label = {"clean": "clean", "search": "search", "scan": "scan"}.get(
                job_kind, job_kind
            )
            raise BusyError(
                f"⚡ Pehle wala **{label}** abhi chal raha hai.\n"
                "Roko: `/cancel` · phir dubara try."
            )

        async with chat_lock:
            try:
                yield self.client
            finally:
                self.chat_slots.release()

    def stats_line(self) -> str:
        free_slots = getattr(self.chat_slots, "_value", MAX_PARALLEL_CHATS)
        return (
            f"👷 Workers: **{MAX_PARALLEL_CHATS}** users · "
            f"**{PANEL_CONCURRENCY}** parallel DB · slots free: **{free_slots}**"
        )