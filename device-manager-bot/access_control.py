"""Owner + authorized Telegram users (persisted)."""
from __future__ import annotations

import json
import os
from pathlib import Path

STORE = Path(os.getenv("AUTH_STORE_PATH", "panel_store/authorized.json"))


def _owner_ids() -> set[int]:
    raw = os.getenv("OWNER_CHAT_IDS", "") or os.getenv("OWNER_CHAT_ID", "")
    ids = {int(x.strip()) for x in raw.split(",") if x.strip().isdigit()}
    if ids:
        return ids
    boot = os.getenv("ALLOWED_CHAT_IDS", "")
    for x in boot.split(","):
        if x.strip().isdigit():
            ids.add(int(x.strip()))
            break
    return ids


def _load_ids() -> set[int]:
    if not STORE.is_file():
        return set()
    try:
        data = json.loads(STORE.read_text(encoding="utf-8"))
        return {int(x) for x in data.get("authorized", []) if str(x).lstrip("-").isdigit()}
    except (json.JSONDecodeError, OSError, ValueError):
        return set()


def _save_ids(ids: set[int]) -> None:
    STORE.parent.mkdir(parents=True, exist_ok=True)
    STORE.write_text(
        json.dumps({"authorized": sorted(ids)}, ensure_ascii=False),
        encoding="utf-8",
    )


def bootstrap_from_env() -> None:
    """Merge ALLOWED_CHAT_IDS into store on first run."""
    env_ids = {
        int(x.strip())
        for x in os.getenv("ALLOWED_CHAT_IDS", "").split(",")
        if x.strip().isdigit()
    }
    ids = _load_ids()
    merged = ids | env_ids | _owner_ids()
    if merged != ids:
        _save_ids(merged)


def is_owner(chat_id: int) -> bool:
    return chat_id in _owner_ids()


def is_authorized(chat_id: int) -> bool:
    if not os.getenv("OWNER_CHAT_IDS") and not os.getenv("OWNER_CHAT_ID"):
        boot = os.getenv("ALLOWED_CHAT_IDS", "").strip()
        if not boot:
            return True
    if is_owner(chat_id):
        return True
    if chat_id in _load_ids():
        return True
    return chat_id in {
        int(x.strip())
        for x in os.getenv("ALLOWED_CHAT_IDS", "").split(",")
        if x.strip().isdigit()
    }


def list_authorized() -> tuple[set[int], set[int]]:
    return _owner_ids(), _load_ids()


def authorize(chat_id: int) -> bool:
    if is_owner(chat_id):
        return False
    ids = _load_ids()
    if chat_id in ids:
        return False
    ids.add(chat_id)
    _save_ids(ids)
    return True


def revoke(chat_id: int) -> bool:
    if is_owner(chat_id):
        return False
    ids = _load_ids()
    if chat_id not in ids:
        return False
    ids.remove(chat_id)
    _save_ids(ids)
    return True