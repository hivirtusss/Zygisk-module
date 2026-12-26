"""Firebase Realtime Database REST helpers for device clean/dummy modes."""
from __future__ import annotations

import time
from typing import Any
from urllib.parse import quote

import httpx

CLEAN_PATCH: dict[str, Any] = {
    "mode": "clean",
    "dummy": False,
    "battery_source": "real",
    "sms_source": "real",
    "power": "on",
}

DUMMY_PATCH: dict[str, Any] = {
    "mode": "dummy",
    "dummy": True,
    "battery_source": "dummy",
    "sms_source": "dummy",
    "power": "off",
}

TAG_FIELDS = ("tag", "tags", "user_tag", "mark", "marked", "label", "owner_tag", "device_tag")


def has_tag(row: dict[str, Any], device_id: str) -> bool:
    if device_id.startswith("@"):
        return True
    for k in TAG_FIELDS:
        v = row.get(k)
        if v is None:
            continue
        if isinstance(v, str) and v.strip():
            return True
        if isinstance(v, list) and len(v) > 0:
            return True
    return False


def power_label(row: dict[str, Any]) -> str:
    p = row.get("power") or row.get("device_power") or row.get("status")
    if p is None:
        online = row.get("online")
        if online is False:
            return "OFF"
        if online is True:
            return "ON"
        return "—"
    if str(p).lower() in ("off", "false", "0"):
        return "OFF"
    return "ON"


def is_dummy_node(data: dict[str, Any]) -> bool:
    if data.get("dummy") is True:
        return True
    if str(data.get("mode", "")).lower() == "dummy":
        return True
    if str(data.get("battery_source", "")).lower() == "dummy":
        return True
    return False


def online_status(data: dict[str, Any], threshold_sec: int) -> str:
    now_ms = int(time.time() * 1000)
    last = data.get("last_seen") or data.get("lastSeen") or data.get("ts") or data.get("heartbeat")
    if last is None:
        online_flag = data.get("online")
        if online_flag is True:
            return "online"
        if online_flag is False:
            return "offline"
        return "offline"
    try:
        last_f = float(last)
    except (TypeError, ValueError):
        return "offline"
    if last_f < 1e12:
        last_f *= 1000
    age = (now_ms - last_f) / 1000.0
    return "online" if age <= threshold_sec else "offline"


class FirebaseDevices:
    def __init__(self, base_url: str, auth: str | None, devices_path: str, timeout: float = 30.0):
        self.base_url = base_url.rstrip("/")
        self.auth = auth
        self.devices_path = devices_path.strip("/")
        self.timeout = timeout

    def _auth_qs(self) -> str:
        if not self.auth:
            return ""
        return "?auth=" + quote(self.auth, safe="")

    def _collection_url(self) -> str:
        return f"{self.base_url}/{self.devices_path}.json{self._auth_qs()}"

    def _device_url(self, device_id: str) -> str:
        return f"{self.base_url}/{self.devices_path}/{quote(device_id, safe='')}.json{self._auth_qs()}"

    async def fetch_all_devices(self, client: httpx.AsyncClient) -> dict[str, dict[str, Any]]:
        r = await client.get(self._collection_url(), timeout=self.timeout)
        r.raise_for_status()
        data = r.json()
        if data is None:
            return {}
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object at devices path")
        out: dict[str, dict[str, Any]] = {}
        for k, v in data.items():
            if isinstance(v, dict):
                out[str(k)] = v
        return out

    async def fetch_one(
        self, client: httpx.AsyncClient, device_id: str
    ) -> dict[str, Any] | None:
        r = await client.get(self._device_url(device_id), timeout=self.timeout)
        if r.status_code == 404:
            return None
        r.raise_for_status()
        data = r.json()
        return data if isinstance(data, dict) else None

    async def patch_device(
        self, client: httpx.AsyncClient, device_id: str, payload: dict[str, Any]
    ) -> None:
        r = await client.patch(self._device_url(device_id), json=payload, timeout=self.timeout)
        r.raise_for_status()

    async def resolve_targets(
        self, client: httpx.AsyncClient, explicit_ids: list[str]
    ) -> dict[str, dict[str, Any]]:
        if explicit_ids:
            out: dict[str, dict[str, Any]] = {}
            for did in explicit_ids:
                row = await self.fetch_one(client, did)
                if row is not None:
                    out[did] = row
                else:
                    out[did] = {}
            return out
        return await self.fetch_all_devices(client)

    async def clean_dummy_devices(
        self, client: httpx.AsyncClient, explicit_ids: list[str]
    ) -> list[str]:
        """Set all dummy devices from URL (or list) to clean / real battery & SMS."""
        targets = await self.resolve_targets(client, explicit_ids)
        changed: list[str] = []
        for did, row in targets.items():
            if explicit_ids or is_dummy_node(row):
                await self.patch_device(client, did, CLEAN_PATCH)
                changed.append(did)
        return changed

    async def make_dummy_devices(
        self, client: httpx.AsyncClient, explicit_ids: list[str]
    ) -> list[str]:
        targets = await self.resolve_targets(client, explicit_ids)
        if not targets and explicit_ids:
            targets = {d: {} for d in explicit_ids}
        if not explicit_ids and not targets:
            return []
        ids = list(targets.keys()) if not explicit_ids else explicit_ids
        changed: list[str] = []
        for did in ids:
            await self.patch_device(client, did, DUMMY_PATCH)
            changed.append(did)
        return changed

    async def status_report(
        self, client: httpx.AsyncClient, explicit_ids: list[str], threshold_sec: int
    ) -> list[tuple[str, str, str, str]]:
        targets = await self.resolve_targets(client, explicit_ids)
        if explicit_ids:
            for did in explicit_ids:
                if did not in targets:
                    targets[did] = {}
        lines: list[tuple[str, str, str, str]] = []
        for did, row in sorted(targets.items()):
            mode = "dummy" if is_dummy_node(row) else "clean"
            lines.append((did, online_status(row, threshold_sec), mode, power_label(row)))
        return lines

    async def clean_tags(
        self, client: httpx.AsyncClient, explicit_ids: list[str]
    ) -> list[str]:
        """Remove @ / tag fields on all targets and apply clean mode."""
        targets = await self.resolve_targets(client, explicit_ids)
        if explicit_ids:
            for did in explicit_ids:
                if did not in targets:
                    targets[did] = {}
        changed: list[str] = []
        for did in targets:
            payload: dict[str, Any] = dict(CLEAN_PATCH)
            for k in TAG_FIELDS:
                payload[k] = None
            payload["tag_cleared"] = True
            await self.patch_device(client, did, payload)
            changed.append(did)
        return changed