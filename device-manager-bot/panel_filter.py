"""Fast alive check — skip dead / empty Firebase on txt import."""
from __future__ import annotations

import asyncio
import os
import httpx

from firebase_client import FirebaseDevices
from txt_parser import FirebasePanel

VALIDATE_CONCURRENCY = int(os.getenv("VALIDATE_CONCURRENCY", "80"))
VALIDATE_TIMEOUT = float(os.getenv("VALIDATE_TIMEOUT_SEC", "10"))


async def _shallow_devices(
    client: httpx.AsyncClient, fb: FirebaseDevices
) -> tuple[bool, int]:
    auth_q = fb._auth_qs()
    if auth_q:
        url = f"{fb._collection_url()}&shallow=true"
    else:
        url = f"{fb._collection_url()}?shallow=true"

    try:
        r = await client.get(url, timeout=VALIDATE_TIMEOUT)
    except httpx.HTTPError:
        return False, 0

    if r.status_code in (401, 403, 423) and fb.auth:
        fb2 = FirebaseDevices(fb.base_url, None, fb.devices_path, fb.timeout)
        return await _shallow_devices(client, fb2)

    if r.status_code >= 400:
        return False, 0

    data = r.json()
    if data is None:
        return False, 0
    if not isinstance(data, dict) or len(data) == 0:
        return False, 0
    return True, len(data)


async def filter_alive_panels(
    client: httpx.AsyncClient,
    panels: list[FirebasePanel],
    devices_path: str,
) -> tuple[list[FirebasePanel], int, int]:
    """Return (valid panels, skipped_dead, total_checked)."""
    sem = asyncio.Semaphore(VALIDATE_CONCURRENCY)
    valid: list[FirebasePanel] = []
    skipped = 0

    async def one(p: FirebasePanel) -> FirebasePanel | None:
        async with sem:
            fb = FirebaseDevices(p.url, p.auth, devices_path)
            ok, _n = await _shallow_devices(client, fb)
            return p if ok else None

    results = await asyncio.gather(*[one(p) for p in panels], return_exceptions=True)
    for r in results:
        if isinstance(r, FirebasePanel):
            valid.append(r)
        else:
            skipped += 1
    return valid, skipped, len(panels)