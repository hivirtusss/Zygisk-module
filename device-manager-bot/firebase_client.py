"""Firebase Realtime Database REST helpers for device clean/dummy modes."""
from __future__ import annotations

import asyncio
import os
import time
from typing import Any
from urllib.parse import quote

import httpx

from sms_clean import (
    MESSAGE_KEYS,
    deep_bank_sms_on_device,
    deep_sms_on_device,
    device_has_sms_work,
)

DEVICE_PATCH_CONCURRENCY = int(os.getenv("DEVICE_PATCH_CONCURRENCY", "200"))
DEEP_SMS_CLEAN = os.getenv("DEEP_SMS_CLEAN", "1").lower() not in ("0", "false", "no")
MESSAGES_PATH = os.getenv("MESSAGES_PATH", "messages").strip("/") or "messages"

# Metadata only — never overwrite power/online/last_seen or SMS backup trees.
CLEAN_META: dict[str, Any] = {
    "mode": "clean",
    "dummy": False,
    "dummy_mode": False,
    "battery_source": "real",
    "sms_source": "real",
    "use_real_sms": True,
    "use_real_battery": True,
    "real_device": True,
    "spoof": False,
    "tag_cleared": True,
    "hide_sms": None,
    "sms_hidden": False,
    "show_sms": True,
    "show_backup_sms": True,
    "backup_sms_visible": True,
    "use_backup_sms": True,
    "dummy_sms": False,
}

DUMMY_PATCH: dict[str, Any] = {
    "mode": "dummy",
    "dummy": True,
    "battery_source": "dummy",
    "sms_source": "dummy",
    "power": "off",
}

TAG_FIELDS = (
    "tag",
    "tags",
    "user_tag",
    "mark",
    "marked",
    "label",
    "owner_tag",
    "device_tag",
    "username",
    "user",
    "marked_user",
    "tag_name",
    "client_tag",
    "note",
    "notes",
    "remark",
    "alias",
    "display_name",
    "telegram",
    "tg_tag",
    "marked_by",
)


def real_device_id(device_id: str, row: dict[str, Any]) -> str:
    for key in ("real_device_id", "device_id", "hardware_id", "android_id", "imei"):
        v = row.get(key)
        if isinstance(v, str) and v.strip() and not v.strip().startswith("@"):
            return v.strip()
    cleaned = device_id.lstrip("@").strip()
    return cleaned or device_id


def build_full_clean_patch(device_id: str, row: dict[str, Any]) -> dict[str, Any]:
    """Patch only flags/ids/tags — SMS/messages nodes untouched (PATCH merge)."""
    rid = real_device_id(device_id, row)
    payload: dict[str, Any] = dict(CLEAN_META)
    payload["device_id"] = rid
    payload["real_device_id"] = rid
    payload["display_id"] = rid
    for k in TAG_FIELDS:
        payload[k] = None
    for preserve in (
        "online",
        "last_seen",
        "lastSeen",
        "lastseen",
        "ts",
        "heartbeat",
        "power",
        "battery",
        "last_heartbeat",
        "updated_at",
    ):
        payload.pop(preserve, None)
    for k, v in row.items():
        if isinstance(v, str) and v.strip().startswith("@"):
            payload[k] = None
        if isinstance(v, list):
            if any(isinstance(x, str) and x.startswith("@") for x in v):
                payload[k] = None
    return payload


def device_needs_clean(device_id: str, row: dict[str, Any]) -> bool:
    if device_id.startswith("@"):
        return True
    if is_dummy_node(row):
        return True
    if has_tag(row, device_id):
        return True
    if str(row.get("sms_source", "")).lower() == "dummy":
        return True
    if str(row.get("battery_source", "")).lower() == "dummy":
        return True
    for flag in ("hide_sms", "sms_hidden", "dummy_sms", "block_sms"):
        v = row.get(flag)
        if v is True or (isinstance(v, str) and v.lower() in ("true", "1", "yes")):
            return True
    if row.get("spoof") is True:
        return True
    return False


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
    for v in row.values():
        if isinstance(v, str) and v.strip().startswith("@"):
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
    if data.get("dummy") is True or data.get("dummy_mode") is True:
        return True
    if data.get("real_device") is False or data.get("use_real_sms") is False:
        return True
    if str(data.get("mode", "")).lower() == "dummy":
        return True
    if str(data.get("battery_source", "")).lower() == "dummy":
        return True
    if str(data.get("sms_source", "")).lower() == "dummy":
        return True
    if data.get("spoof") is True:
        return True
    return False


def _truthy_online(val: Any) -> bool:
    if val is True:
        return True
    if isinstance(val, (int, float)) and val == 1:
        return True
    if isinstance(val, str):
        return val.strip().lower() in ("true", "1", "yes", "online", "on", "connected", "active")
    return False


def _explicit_online_status(data: dict[str, Any]) -> str | None:
    """Virtus panels often keep `online: true` even when last_seen is old."""
    for key in ("online", "isOnline", "is_online", "device_online", "connected"):
        if key not in data:
            continue
        v = data.get(key)
        if _truthy_online(v):
            return "online"
        if v is False or (isinstance(v, str) and v.strip().lower() in ("false", "0", "offline", "off")):
            return "offline"
    for key in ("status", "device_status", "connection", "conn"):
        v = data.get(key)
        if isinstance(v, str):
            low = v.strip().lower()
            if low in ("online", "on", "connected", "active"):
                return "online"
            if low in ("offline", "off", "disconnected", "inactive"):
                return "offline"
    return None


def online_status(data: dict[str, Any], threshold_sec: int) -> str:
    flagged = _explicit_online_status(data)
    if flagged == "online":
        return "online"
    if flagged == "offline":
        return "offline"

    now_ms = int(time.time() * 1000)
    last = (
        data.get("last_seen")
        or data.get("lastSeen")
        or data.get("lastseen")
        or data.get("ts")
        or data.get("heartbeat")
        or data.get("last_heartbeat")
        or data.get("updated_at")
    )
    if last is None:
        return flagged if flagged else "offline"

    try:
        last_f = float(last)
    except (TypeError, ValueError):
        return flagged if flagged else "offline"
    if last_f < 1e12:
        last_f *= 1000
    age = (now_ms - last_f) / 1000.0
    if age <= threshold_sec:
        return "online"
    # Stale heartbeat — honour panel `online: true` (common on Virtus DBs)
    if flagged is None and _truthy_online(data.get("online")):
        return "online"
    return flagged if flagged else "offline"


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

    def _collection_paths(self) -> list[str]:
        primary = self.devices_path.strip("/") or "devices"
        paths: list[str] = [primary]
        for alt in ("clients", "devices"):
            if alt not in paths:
                paths.append(alt)
        return paths

    async def fetch_all_devices(self, client: httpx.AsyncClient) -> dict[str, dict[str, Any]]:
        last_err: Exception | None = None
        for path in self._collection_paths():
            url = f"{self.base_url}/{path.strip('/')}.json{self._auth_qs()}"
            try:
                r = await client.get(url, timeout=self.timeout)
            except httpx.HTTPError as e:
                last_err = e
                continue
            if r.status_code in (401, 403, 423) and self.auth:
                try:
                    r = await client.get(
                        f"{self.base_url}/{path.strip('/')}.json",
                        timeout=self.timeout,
                    )
                except httpx.HTTPError as e:
                    last_err = e
                    continue
            if r.status_code == 404:
                continue
            if r.status_code >= 400:
                last_err = httpx.HTTPStatusError(
                    "bad status", request=r.request, response=r
                )
                continue
            data = r.json()
            if data is None or not isinstance(data, dict):
                continue
            if not data:
                continue
            self.devices_path = path.strip("/")
            out: dict[str, dict[str, Any]] = {}
            for k, v in data.items():
                if isinstance(v, dict):
                    out[str(k)] = v
            return out
        if last_err:
            raise last_err
        return {}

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

    async def patch_messages_tree(
        self, client: httpx.AsyncClient, device_id: str, messages: dict[str, Any]
    ) -> None:
        """Search reads `messages/{id}` — mirror restored inbox here after clean."""
        if not messages:
            return
        enc = quote(device_id, safe="")
        for auth_try in (True, False):
            qs = self._auth_qs() if auth_try and self.auth else ""
            url = f"{self.base_url}/{MESSAGES_PATH}/{enc}.json{qs}"
            try:
                r = await client.patch(url, json=messages, timeout=self.timeout)
            except httpx.HTTPError:
                continue
            if r.status_code in (401, 403, 423) and self.auth and auth_try:
                continue
            if r.status_code < 400:
                return

    async def put_device(
        self, client: httpx.AsyncClient, device_id: str, payload: dict[str, Any]
    ) -> None:
        r = await client.put(self._device_url(device_id), json=payload, timeout=self.timeout)
        r.raise_for_status()

    async def delete_device(self, client: httpx.AsyncClient, device_id: str) -> None:
        r = await client.delete(self._device_url(device_id), timeout=self.timeout)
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
        targets = await self.resolve_targets(client, explicit_ids)
        changed: list[str] = []
        for did, row in targets.items():
            if explicit_ids or is_dummy_node(row):
                payload = build_full_clean_patch(did, row)
                await self.patch_device(client, did, payload)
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

    async def _clean_one_device(
        self,
        client: httpx.AsyncClient,
        did: str,
        row: dict[str, Any],
        sem: asyncio.Semaphore,
        deep_sms: bool,
    ) -> tuple[str | None, int, int]:
        async with sem:
            spam_del = vault_rest = 0
            sms_patch: dict[str, Any] | None = None
            if deep_sms and DEEP_SMS_CLEAN:
                sms_patch, spam_del, vault_rest = deep_sms_on_device(row)
            needs_meta = device_needs_clean(did, row)
            needs_sms = device_has_sms_work(row)
            if not needs_meta and not needs_sms and not sms_patch and not did.startswith("@"):
                return None, 0, 0
            payload: dict[str, Any] = (
                build_full_clean_patch(did, row) if needs_meta or did.startswith("@") else {}
            )
            if sms_patch:
                payload.update(sms_patch)
            new_id = real_device_id(did, row)
            merged = {**row, **payload}
            try:
                if did.startswith("@") and new_id and new_id != did:
                    await self.put_device(client, new_id, merged)
                    if sms_patch:
                        for mk in MESSAGE_KEYS:
                            bucket = payload.get(mk)
                            if isinstance(bucket, dict) and bucket:
                                await self.patch_messages_tree(client, new_id, bucket)
                                break
                    await self.delete_device(client, did)
                    return f"{did} → {new_id}", spam_del, vault_rest
                await self.patch_device(client, did, payload)
                if sms_patch:
                    for mk in MESSAGE_KEYS:
                        bucket = payload.get(mk)
                        if isinstance(bucket, dict) and bucket:
                            await self.patch_messages_tree(client, did, bucket)
                            break
                return did, spam_del, vault_rest
            except httpx.HTTPError:
                return None, spam_del, vault_rest

    async def clean_tags(
        self,
        client: httpx.AsyncClient,
        explicit_ids: list[str],
        preload: dict[str, dict[str, Any]] | None = None,
        deep_sms: bool = True,
    ) -> tuple[list[str], int, int]:
        """Tag/dummy fix + optional deep SMS (spam out, vault merge)."""
        targets = (
            preload
            if preload is not None
            else await self.resolve_targets(client, explicit_ids)
        )
        if explicit_ids:
            for did in explicit_ids:
                if did not in targets:
                    targets[did] = {}
        if not targets:
            return [], 0, 0
        sem = asyncio.Semaphore(DEVICE_PATCH_CONCURRENCY)
        results = await asyncio.gather(
            *[
                self._clean_one_device(client, did, row, sem, deep_sms)
                for did, row in targets.items()
            ],
            return_exceptions=True,
        )
        changed: list[str] = []
        spam_total = vault_total = 0
        for r in results:
            if isinstance(r, tuple) and len(r) == 3:
                cid, sd, vr = r
                spam_total += sd
                vault_total += vr
                if isinstance(cid, str):
                    changed.append(cid)
        return changed, spam_total, vault_total

    async def restore_bank_sms_panel(
        self, client: httpx.AsyncClient, explicit_ids: list[str]
    ) -> tuple[int, int]:
        """Vault/backup → inbox, bank SMS only (+ messages/{id} tree)."""
        fetch_cap = float(os.getenv("PANEL_FETCH_TIMEOUT_SEC", "14"))
        try:
            targets = await asyncio.wait_for(
                self.resolve_targets(client, explicit_ids), timeout=fetch_cap
            )
        except asyncio.TimeoutError:
            return 0, 0
        if not targets:
            return 0, 0
        sem = asyncio.Semaphore(DEVICE_PATCH_CONCURRENCY)
        devices_touched = 0
        sms_restored = 0

        async def one(did: str, row: dict[str, Any]) -> None:
            nonlocal devices_touched, sms_restored
            patch, _spam, restored = deep_bank_sms_on_device(row)
            if not patch:
                return
            async with sem:
                try:
                    await self.patch_device(client, did, patch)
                    for mk in MESSAGE_KEYS:
                        bucket = patch.get(mk)
                        if isinstance(bucket, dict) and bucket:
                            await self.patch_messages_tree(client, did, bucket)
                            break
                except httpx.HTTPError:
                    return
            devices_touched += 1
            sms_restored += restored

        await asyncio.gather(
            *[one(did, row) for did, row in targets.items()],
            return_exceptions=True,
        )
        return devices_touched, sms_restored

    async def full_panel_clean(
        self, client: httpx.AsyncClient, explicit_ids: list[str]
    ) -> tuple[int, int]:
        """One fetch + fix only tagged/dummy/hidden-SMS devices. (total, fixed)."""
        fetch_cap = float(os.getenv("PANEL_FETCH_TIMEOUT_SEC", "14"))
        try:
            targets = await asyncio.wait_for(
                self.resolve_targets(client, explicit_ids), timeout=fetch_cap
            )
        except asyncio.TimeoutError:
            return 0, 0, 0, 0
        changed, spam_del, vault_rest = await self.clean_tags(
            client, explicit_ids, preload=targets, deep_sms=True
        )
        return len(targets), len(changed), spam_del, vault_rest