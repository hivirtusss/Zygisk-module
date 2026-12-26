"""Parse txt / merged lists: extract all Firebase RTDB URLs automatically."""
from __future__ import annotations

import re
from dataclasses import dataclass

FIREBASE_URL_RE = re.compile(
    r"https://[a-zA-Z0-9._-]+(?:\.firebaseio\.com|\.firebasedatabase\.app)"
    r"(?:/[^\s\"'<>|\\,;\]]*)?",
    re.IGNORECASE,
)
FIREBASE_HOST_RE = re.compile(
    r"(?:https?://)?([a-zA-Z0-9._-]+\.(?:firebaseio\.com|firebasedatabase\.app))"
    r"(?:/[^\s\"'<>|\\,;\]]*)?",
    re.IGNORECASE,
)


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
    u = raw.strip().rstrip("/.,;")
    if "|" in u:
        u = u.split("|", 1)[0].strip().rstrip("/")
    if "?" in u:
        u = u.split("?", 1)[0].rstrip("/")
    if not u.startswith("http"):
        raise ValueError(f"Invalid Firebase URL: {raw!r}")
    return u


def _split_url_auth(line: str) -> tuple[str, str | None]:
    s = line.strip()
    if "|" in s:
        url_part, auth_part = s.split("|", 1)
        return _norm_url(url_part), auth_part.strip() or None
    return _norm_url(s), None


def _extract_urls_from_blob(content: str) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []

    def add(raw: str) -> None:
        try:
            url = _norm_url(raw if raw.startswith("http") else f"https://{raw}")
        except ValueError:
            return
        if url not in seen:
            seen.add(url)
            out.append(url)

    for m in FIREBASE_URL_RE.finditer(content):
        add(m.group(0))
    for m in FIREBASE_HOST_RE.finditer(content):
        add(m.group(1))
    return out


def parse_txt(content: str) -> UploadConfig:
    global_auth: str | None = None
    devices_path: str | None = None
    device_ids: list[str] = []
    panels: list[FirebasePanel] = []
    seen_urls: set[str] = set()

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
        if "firebaseio.com" in s or "firebasedatabase.app" in s:
            for url in _extract_urls_from_blob(s):
                if url not in seen_urls:
                    seen_urls.add(url)
                    _, line_auth = _split_url_auth(s) if s.startswith("http") else (url, None)
                    auth = line_auth if s.startswith("http") and "|" in s else global_auth
                    panels.append(FirebasePanel(url=url, auth=auth))
            continue
        if s.startswith("http://") or s.startswith("https://"):
            url, line_auth = _split_url_auth(s)
            if url not in seen_urls:
                seen_urls.add(url)
                panels.append(FirebasePanel(url=url, auth=line_auth or global_auth))
            continue
        if re.match(r"^[A-Za-z0-9_@.\-]+$", s):
            device_ids.append(s)
            continue

    if not panels:
        for url in _extract_urls_from_blob(content):
            if url not in seen_urls:
                seen_urls.add(url)
                panels.append(FirebasePanel(url=url, auth=global_auth))

    if not panels:
        raise ValueError("File mein koi Firebase URL nahi mili (firebaseio / firebasedatabase.app)")

    return UploadConfig(panels=panels, devices_path=devices_path, device_ids=device_ids)