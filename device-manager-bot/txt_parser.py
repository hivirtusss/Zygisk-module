"""Parse uploaded .txt into Firebase base URL, auth, and optional device IDs."""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class UploadConfig:
    firebase_url: str
    auth: str | None
    device_ids: list[str]
    devices_path: str | None


def _norm_url(raw: str) -> str:
    u = raw.strip().rstrip("/")
    if not u.startswith("http"):
        raise ValueError(f"Invalid Firebase URL line: {raw!r}")
    return u


def parse_txt(content: str) -> UploadConfig:
    firebase_url: str | None = None
    auth: str | None = None
    devices_path: str | None = None
    device_ids: list[str] = []

    for line in content.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        upper = s.upper()
        if upper.startswith("AUTH=") or upper.startswith("FIREBASE_KEY="):
            auth = s.split("=", 1)[1].strip() or None
            continue
        if upper.startswith("DEVICES_PATH=") or upper.startswith("PATH="):
            devices_path = s.split("=", 1)[1].strip().strip("/") or None
            continue
        if upper.startswith("FIREBASE_URL="):
            firebase_url = _norm_url(s.split("=", 1)[1])
            continue
        if s.startswith("http://") or s.startswith("https://"):
            if firebase_url is None:
                firebase_url = _norm_url(s)
            else:
                device_ids.append(s)
            continue
        if re.match(r"^[A-Za-z0-9_\-./]+$", s):
            device_ids.append(s)
            continue
        raise ValueError(f"Unrecognized line: {line!r}")

    if not firebase_url:
        raise ValueError(
            "No Firebase URL in file. Put URL on first line or FIREBASE_URL=..."
        )
    return UploadConfig(
        firebase_url=firebase_url,
        auth=auth,
        device_ids=device_ids,
        devices_path=devices_path,
    )