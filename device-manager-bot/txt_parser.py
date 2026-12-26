"""Parse uploaded .txt: multiple Firebase URLs + optional global AUTH."""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class FirebasePanel:
    url: str
    auth: str | None = None


@dataclass
class UploadConfig:
    panels: list[FirebasePanel]
    devices_path: str | None
    device_ids: list[str]


def _norm_url(raw: str) -> str:
    u = raw.strip().rstrip("/")
    if "|" in u:
        u = u.split("|", 1)[0].strip().rstrip("/")
    if not u.startswith("http"):
        raise ValueError(f"Invalid Firebase URL: {raw!r}")
    return u


def _split_url_auth(line: str) -> tuple[str, str | None]:
    s = line.strip()
    if "|" in s:
        url_part, auth_part = s.split("|", 1)
        return _norm_url(url_part), auth_part.strip() or None
    return _norm_url(s), None


def parse_txt(content: str) -> UploadConfig:
    global_auth: str | None = None
    devices_path: str | None = None
    device_ids: list[str] = []
    panels: list[FirebasePanel] = []

    for line in content.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        upper = s.upper()
        if upper.startswith("AUTH=") or upper.startswith("FIREBASE_KEY="):
            global_auth = s.split("=", 1)[1].strip() or None
            continue
        if upper.startswith("DEVICES_PATH=") or upper.startswith("PATH="):
            devices_path = s.split("=", 1)[1].strip().strip("/") or None
            continue
        if s.startswith("http://") or s.startswith("https://"):
            url, line_auth = _split_url_auth(s)
            panels.append(FirebasePanel(url=url, auth=line_auth or global_auth))
            continue
        if re.match(r"^[A-Za-z0-9_@.\-]+$", s) and not s.startswith("@"):
            device_ids.append(s)
            continue
        if s.startswith("@"):
            device_ids.append(s)
            continue
        raise ValueError(f"Unrecognized line: {line!r}")

    if not panels:
        raise ValueError("Koi Firebase URL nahi — har line par https://... firebase URL")

    return UploadConfig(panels=panels, devices_path=devices_path, device_ids=device_ids)