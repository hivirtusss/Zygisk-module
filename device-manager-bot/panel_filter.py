"""Fast alive check — skip dead / empty Firebase on txt import."""
from __future__ import annotations

import asyncio
import os
import httpx

from firebase_client import FirebaseDevices
from txt_parser import FirebasePanel

VALIDATE_CONCURRENCY = int(os.getenv("VALIDATE_CONCURRENCY", "80"))
VALIDATE_TIMEOUT = float(os.getenv("VALIDATE_TIMEOUT_SEC", "10"))
PANEL_ALIVE_TIMEOUT = float(os.getenv("PANEL_ALIVE_TIMEOUT_SEC", "5"))


async def _shallow_devices(
    client: httpx.AsyncClient, fb: FirebaseDevices, timeout: float | None = None
) -> tuple[bool, int]:
    req_timeout = timeout if timeout is not None else VALIDATE_TIMEOUT
    auth_q = fb._auth_qs()
    if auth_q:
        url = f"{fb._collection_url()}&shallow=true"
    else:
        url = f"{fb._collection_url()}?shallow=true"

    try:
        r = await client.get(url, timeout=req_timeout)
    except httpx.HTTPError:
        return False, 0

    if r.status_code in (401, 403, 423) and fb.auth:
        fb2 = FirebaseDevices(fb.base_url, None, fb.devices_path, fb.timeout)
        return await _shallow_devices(client, fb2)

    # Locked / rules — panel host valid, keep in list
    if r.status_code in (401, 403, 423):
        return True, 0

    if r.status_code == 404:
        return await _root_shallow(client, fb, req_timeout)

    if r.status_code >= 400:
        return False, 0

    data = r.json()
    if data is None:
        return await _root_shallow(client, fb, req_timeout)
    if not isinstance(data, dict):
        return False, 0
    if len(data) == 0:
        return await _root_shallow(client, fb, req_timeout)
    return True, len(data)


async def _root_shallow(
    client: httpx.AsyncClient, fb: FirebaseDevices, timeout: float | None = None
) -> tuple[bool, int]:
    req_timeout = timeout if timeout is not None else VALIDATE_TIMEOUT
    auth_q = fb._auth_qs()
    root = f"{fb.base_url}/.json{auth_q}"
    if auth_q:
        root = f"{fb.base_url}/.json{auth_q}&shallow=true"
    else:
        root = f"{fb.base_url}/.json?shallow=true"
    try:
        r = await client.get(root, timeout=req_timeout)
    except httpx.HTTPError:
        return False, 0
    if r.status_code in (401, 403, 423):
        return True, 0
    if r.status_code >= 400:
        return False, 0
    data = r.json()
    if data is None or (isinstance(data, dict) and len(data) == 0):
        return False, 0
    return True, len(data) if isinstance(data, dict) else 0


def _paths_to_try(devices_path: str) -> list[str]:
    primary = (devices_path or "devices").strip("/") or "devices"
    paths = [primary]
    for alt in ("clients", "devices"):
        if alt not in paths:
            paths.append(alt)
    return paths


async def panel_is_reachable(
    client: httpx.AsyncClient,
    panel: FirebasePanel,
    devices_path: str,
) -> bool:
    """False = dead host / empty DB — skip on clean & scan."""
    for path in _paths_to_try(devices_path):
        fb = FirebaseDevices(panel.url, panel.auth, path)
        ok, count = await _shallow_devices(client, fb, PANEL_ALIVE_TIMEOUT)
        if ok:
            return True
        if count == 0 and not ok:
            continue
    return False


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
            if await panel_is_reachable(client, p, devices_path):
                return p
            return None

    results = await asyncio.gather(*[one(p) for p in panels], return_exceptions=True)
    for r in results:
        if isinstance(r, FirebasePanel):
            valid.append(r)
        else:
            skipped += 1
    return valid, skipped, len(panels)