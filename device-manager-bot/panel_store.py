"""Persist merged Firebase list per chat (survives bot restart)."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from txt_parser import UploadConfig, FirebasePanel

STORE_DIR = Path(os.getenv("PANEL_STORE_DIR", "panel_store"))


def _path(chat_id: int) -> Path:
    STORE_DIR.mkdir(parents=True, exist_ok=True)
    return STORE_DIR / f"{chat_id}.json"


def save_chat_panels(
    chat_id: int,
    panels: list[dict[str, Any]],
    devices_path: str | None,
    device_ids: list[str],
) -> None:
    data = {
        "panels": panels,
        "devices_path": devices_path,
        "device_ids": device_ids,
    }
    _path(chat_id).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


def load_chat_panels(chat_id: int) -> tuple[list[dict[str, Any]], UploadConfig | None]:
    p = _path(chat_id)
    if not p.is_file():
        return [], None
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return [], None
    panels = data.get("panels") or []
    if not isinstance(panels, list):
        panels = []
    cfg = UploadConfig(
        panels=[
            FirebasePanel(url=x["url"], auth=x.get("auth"))
            for x in panels
            if isinstance(x, dict) and x.get("url")
        ],
        devices_path=data.get("devices_path"),
        device_ids=list(data.get("device_ids") or []),
    )
    return panels, cfg


def clear_chat_panels(chat_id: int) -> None:
    p = _path(chat_id)
    if p.is_file():
        p.unlink()