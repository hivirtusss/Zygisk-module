"""Check Firebase RTDB URLs are reachable and look like real panels."""
from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import quote, urlparse

import httpx

from firebase_client import FirebaseDevices


@dataclass
class PanelCheck:
    url: str
    auth: str | None
    label: str
    ok: bool
    detail: str
    device_count: int | None = None


def _short_label(url: str) -> str:
    host = urlparse(url).netloc.split(".")[0] or url
    return host[:32]


async def validate_panel(
    client: httpx.AsyncClient,
    url: str,
    auth: str | None,
    devices_path: str = "devices",
) -> PanelCheck:
    url = url.rstrip("/")
    label = _short_label(url)
    if "firebaseio.com" not in url and "firebasedatabase.app" not in url:
        return PanelCheck(url, auth, label, False, "Not a Firebase RTDB host", None)

    base_q = f"{url}/.json"
    if auth:
        base_q += "?auth=" + quote(auth, safe="")
    try:
        r = await client.get(base_q, timeout=20.0)
    except httpx.HTTPError as e:
        return PanelCheck(url, auth, label, False, f"Network: {e}", None)

    if r.status_code in (401, 403):
        return PanelCheck(url, auth, label, False, "Auth failed (401/403)", None)
    if r.status_code >= 400:
        return PanelCheck(url, auth, label, False, f"HTTP {r.status_code}", None)

    fb = FirebaseDevices(url, auth, devices_path)
    count: int | None = None
    try:
        devices = await fb.fetch_all_devices(client)
        count = len(devices)
    except httpx.HTTPError:
        # Root OK but devices path missing — still valid panel
        count = 0

    if r.json() is None and count == 0:
        return PanelCheck(url, auth, label, True, "Empty DB (valid)", 0)
    return PanelCheck(url, auth, label, True, "Valid", count)