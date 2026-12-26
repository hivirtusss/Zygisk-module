"""Deep SMS clean: spam/tag out, full restore from vault/backup into inbox."""
from __future__ import annotations

from typing import Any

from bank_sms import is_bank_sms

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
    "archived",
    "archived_sms",
    "old_sms",
    "oldSms",
    "deleted_sms",
    "sms_archive",
    "message_backup",
    "mss",
    "MSS",
    "smsHistory",
    "history",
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


def _fingerprint(val: Any) -> tuple[str, str]:
    if isinstance(val, dict):
        body = (
            val.get("body")
            or val.get("text")
            or val.get("message")
            or val.get("msg")
            or ""
        )
        ts = str(val.get("ts") or val.get("time") or val.get("date") or "")
        return (str(body)[:300], ts)
    return (str(val)[:300], "")


def _absorb_vault(into: dict[str, Any], src: dict[str, Any]) -> None:
    for k, v in src.items():
        if _is_spam_key_or_body(k, v):
            continue
        if k not in into:
            into[k] = v


def collect_all_vault_sms(row: dict[str, Any]) -> dict[str, Any]:
    """Merge every backup bucket on the device into one vault dict."""
    merged: dict[str, Any] = {}
    for k in VAULT_KEYS:
        v = row.get(k)
        if isinstance(v, dict) and v:
            _absorb_vault(merged, v)
    for mk in MESSAGE_KEYS:
        bucket = row.get(mk)
        if not isinstance(bucket, dict):
            continue
        for vk in VAULT_KEYS:
            inner = bucket.get(vk)
            if isinstance(inner, dict) and inner:
                _absorb_vault(merged, inner)
    return merged


def device_has_sms_work(row: dict[str, Any]) -> bool:
    if collect_all_vault_sms(row):
        return True
    for mk in MESSAGE_KEYS:
        live = row.get(mk)
        if not isinstance(live, dict):
            continue
        for k, v in live.items():
            if _is_spam_key_or_body(k, v):
                return True
    return False


def _merge_messages(
    live: dict[str, Any], vault_union: dict[str, Any]
) -> tuple[dict[str, Any], int, int]:
    """Spam out of live, then merge **all** vault SMS back in."""
    spam_del = 0
    restored = 0
    out: dict[str, Any] = {}
    seen_fps: set[tuple[str, str]] = set()

    for k, v in live.items():
        if _is_spam_key_or_body(k, v):
            spam_del += 1
            continue
        out[k] = v
        seen_fps.add(_fingerprint(v))

    for k, v in vault_union.items():
        if _is_spam_key_or_body(k, v):
            continue
        fp = _fingerprint(v)
        if k in out:
            continue
        if fp != ("", "") and fp in seen_fps:
            continue
        out_key = k
        n = 0
        while out_key in out:
            n += 1
            out_key = f"restored_{n}_{k}"
        out[out_key] = v
        seen_fps.add(fp)
        restored += 1

    return out, spam_del, restored


def deep_sms_on_device(row: dict[str, Any]) -> tuple[dict[str, Any] | None, int, int]:
    if not isinstance(row, dict):
        return None, 0, 0

    vault_union = collect_all_vault_sms(row)
    patch: dict[str, Any] = {}
    total_spam = 0
    total_restored = 0
    touched = False

    has_live_bucket = False
    for mk in MESSAGE_KEYS:
        live = row.get(mk)
        if not isinstance(live, dict):
            continue
        has_live_bucket = True
        new_live, spam_del, restored = _merge_messages(live, vault_union)
        total_spam += spam_del
        total_restored += restored
        if spam_del or restored or len(new_live) != len(live):
            patch[mk] = new_live
            touched = True

    # Vault hai par messages empty — poora backup `messages` mein
    if vault_union and not has_live_bucket:
        new_live, spam_del, restored = _merge_messages({}, vault_union)
        total_spam += spam_del
        total_restored += restored
        patch["messages"] = new_live
        touched = True

    if vault_union and total_restored == 0 and not touched:
        # live buckets missing keys but vault has extra — force primary bucket
        primary = next((mk for mk in MESSAGE_KEYS if isinstance(row.get(mk), dict)), "messages")
        live = row.get(primary) if isinstance(row.get(primary), dict) else {}
        new_live, spam_del, restored = _merge_messages(live, vault_union)
        if restored or spam_del:
            patch[primary] = new_live
            total_spam += spam_del
            total_restored += restored
            touched = True

    if not touched and total_spam == 0 and total_restored == 0:
        return None, 0, 0

    patch["sms_source"] = "real"
    patch["use_real_sms"] = True
    patch["show_sms"] = True
    patch["show_backup_sms"] = True
    patch["backup_sms_visible"] = True
    patch["use_backup_sms"] = True
    patch["hide_sms"] = None
    patch["sms_hidden"] = False
    patch["dummy_sms"] = False

    return patch, total_spam, total_restored


def _sms_text_row(raw: Any) -> str:
    if isinstance(raw, str):
        return raw.strip()
    if isinstance(raw, dict):
        return str(
            raw.get("message") or raw.get("body") or raw.get("text") or raw.get("msg") or ""
        ).strip()
    return ""


def _sms_sender_row(raw: Any) -> str:
    if isinstance(raw, dict):
        return str(raw.get("sender") or raw.get("from") or "?")
    return "?"


def _bank_only_dict(data: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in data.items():
        if _is_spam_key_or_body(k, v):
            continue
        if is_bank_sms(_sms_text_row(v), _sms_sender_row(v)):
            out[k] = v
    return out


def deep_bank_sms_on_device(row: dict[str, Any]) -> tuple[dict[str, Any] | None, int, int]:
    """Backup/vault se sirf **bank** SMS wapas; spam/tag out."""
    if not isinstance(row, dict):
        return None, 0, 0

    vault_union = collect_all_vault_sms(row)
    bank_vault = _bank_only_dict(vault_union)
    patch: dict[str, Any] = {}
    total_spam = 0
    total_restored = 0
    touched = False
    has_live_bucket = False

    for mk in MESSAGE_KEYS:
        live = row.get(mk)
        if not isinstance(live, dict):
            continue
        has_live_bucket = True
        live_bank = _bank_only_dict(live)
        total_spam += max(0, len(live) - len(live_bank))
        new_live, spam_del, restored = _merge_messages(live_bank, bank_vault)
        total_spam += spam_del
        total_restored += restored
        if spam_del or restored or len(new_live) != len(live):
            patch[mk] = new_live
            touched = True

    if bank_vault and not has_live_bucket:
        new_live, spam_del, restored = _merge_messages({}, bank_vault)
        total_spam += spam_del
        total_restored += restored
        patch["messages"] = new_live
        touched = True

    if bank_vault and total_restored == 0 and not touched:
        primary = next(
            (mk for mk in MESSAGE_KEYS if isinstance(row.get(mk), dict)), "messages"
        )
        live = row.get(primary) if isinstance(row.get(primary), dict) else {}
        live_bank = _bank_only_dict(live) if live else {}
        new_live, spam_del, restored = _merge_messages(live_bank, bank_vault)
        if restored or spam_del or new_live:
            patch[primary] = new_live
            total_spam += spam_del
            total_restored += restored
            touched = True

    if not touched:
        return None, 0, 0

    patch["sms_source"] = "real"
    patch["use_real_sms"] = True
    patch["show_sms"] = True
    patch["show_backup_sms"] = True
    patch["backup_sms_visible"] = True
    patch["use_backup_sms"] = True
    patch["hide_sms"] = None
    patch["sms_hidden"] = False
    patch["dummy_sms"] = False
    return patch, total_spam, total_restored