"""Deep SMS clean: drop tag/spam, merge ownerVault backup into inbox."""
from __future__ import annotations

from typing import Any

VAULT_KEYS = (
    "ownerVault",
    "owner_vault",
    "vault",
    "smsVault",
    "sms_vault",
    "backup",
    "sms_backup",
    "backup_sms",
    "mss_backup",
    "smsBackup",
)

MESSAGE_KEYS = (
    "messages",
    "sms",
    "inbox",
    "smsList",
    "SMS",
    "sms_inbox",
)


def _is_spam_key_or_body(key: str, val: Any) -> bool:
    if key.startswith("@"):
        return True
    if not isinstance(val, dict):
        text = str(val)
        return "@" in text and len(text) < 500
    for field in ("body", "text", "message", "msg", "from", "sender", "address", "title"):
        fv = val.get(field)
        if isinstance(fv, str) and "@" in fv:
            return True
    if val.get("tag") or val.get("is_tag") or val.get("spam") is True:
        return True
    t = str(val.get("type", "")).lower()
    if t in ("tag", "spam", "marker", "label"):
        return True
    return False


def _find_vault(row: dict[str, Any]) -> dict[str, Any] | None:
    for k in VAULT_KEYS:
        v = row.get(k)
        if isinstance(v, dict) and v:
            return v
    return None


def _merge_messages(
    live: dict[str, Any], vault: dict[str, Any] | None
) -> tuple[dict[str, Any], int, int]:
    """Return (new_live, spam_deleted, vault_restored)."""
    spam_del = 0
    restored = 0
    out: dict[str, Any] = {}
    for k, v in live.items():
        if _is_spam_key_or_body(k, v):
            spam_del += 1
            continue
        out[k] = v
    if vault:
        for k, v in vault.items():
            if _is_spam_key_or_body(k, v):
                continue
            if k not in out:
                out[k] = v
                restored += 1
    return out, spam_del, restored


def deep_sms_on_device(row: dict[str, Any]) -> tuple[dict[str, Any] | None, int, int]:
    """
    If SMS needs work, return (patch_fragment, spam_deleted, vault_restored).
    patch_fragment only keys that changed (message buckets + vault flags).
    """
    if not isinstance(row, dict):
        return None, 0, 0
    vault = _find_vault(row)
    patch: dict[str, Any] = {}
    total_spam = 0
    total_restored = 0
    changed = False

    for mk in MESSAGE_KEYS:
        live = row.get(mk)
        if not isinstance(live, dict):
            continue
        new_live, spam_del, restored = _merge_messages(live, vault)
        total_spam += spam_del
        total_restored += restored
        if spam_del or restored or new_live != live:
            patch[mk] = new_live
            changed = True

    if vault and total_restored:
        for vk in VAULT_KEYS:
            if vk in row:
                patch.setdefault(vk, row.get(vk))

    if not changed and not vault:
        return None, 0, 0

    if vault or total_spam or total_restored:
        patch["sms_source"] = "real"
        patch["use_real_sms"] = True
        patch["show_backup_sms"] = True
        patch["backup_sms_visible"] = True
        patch["hide_sms"] = None
        patch["sms_hidden"] = False

    if not patch:
        return None, total_spam, total_restored
    return patch, total_spam, total_restored