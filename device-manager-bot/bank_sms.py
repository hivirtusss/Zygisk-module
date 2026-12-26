"""Bank / avl-bal SMS filter (panel-search-bot bankSms.mjs port)."""
from __future__ import annotations

import re
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")

REAL_BANKS = re.compile(
    r"\b(HDFC|SBI|ICICI|AXIS|KOTAK|PNB|CANARA|BOI|UNION|YES|IDFC|FEDERAL|RBL|BARODA|BOB|INDUS|BANDHAN|BOBSMS|AXISBK|UNIONB)\b",
    re.I,
)
BANK_IN_SENDER = re.compile(
    r"HDFC|SBI|ICICI|AXIS|KOTAK|PNB|CANARA|BOI|UNION|YES|FEDERAL|RBL|IDFC|BARODA|BANK|BNK|BOBSMS|AXISBK",
    re.I,
)
SCAM_BLOCK = re.compile(
    r"betting|casino|rummy|telegram|t\.me|bit\.ly|wa\.me|\.apk|lottery|loan\s*approv|congratul|you\s+won",
    re.I,
)
CREDIT_WORDS = re.compile(r"\b(credit|credited|received|deposited)\b", re.I)
DEBIT_WORDS = re.compile(r"\b(debit|debited|sent|paid|withdrawn)\b", re.I)
BANK_ACTION = re.compile(
    r"\b(debited?|credited?|avl\.?\s*bal|available\s+bal|imps|neft|rtgs|upi|txn|a/c)\b",
    re.I,
)
HAS_MONEY = re.compile(r"(?:Rs\.?\s*|INR\s*|₹\s*)[0-9,]+(?:\.[0-9]{1,2})?", re.I)
AVL_PATTERNS = [
    re.compile(r"Avl\.?\s*Bal[^0-9]*([0-9,]+(?:\.[0-9]{1,2})?)", re.I),
    re.compile(r"Available\s+Bal(?:ance)?[^0-9]*([0-9,]+(?:\.[0-9]{1,2})?)", re.I),
]


def _parse_amount(s: str) -> float:
    try:
        return float(s.replace(",", ""))
    except ValueError:
        return 0.0


def extract_avl_balance(text: str) -> float:
    for p in AVL_PATTERNS:
        m = p.search(text)
        if m and m.group(1):
            v = _parse_amount(m.group(1))
            if 1 <= v < 99_999_999:
                return v
    return 0.0


def extract_txn_amount(text: str) -> float:
    patterns = [
        re.compile(
            r"(?:debited?|credited?|received|sent|upi)[\s\S]{0,120}(?:Rs\.?|INR|₹)\s*([0-9,]+(?:\.[0-9]{1,2})?)",
            re.I,
        ),
        re.compile(
            r"(?:Rs\.?|INR|₹)\s*([0-9,]+(?:\.[0-9]{1,2})?)[\s\S]{0,60}(?:debited?|credited?|sent)",
            re.I,
        ),
    ]
    for p in patterns:
        m = p.search(text)
        if m and m.group(1):
            v = _parse_amount(m.group(1))
            if v >= 1:
                return v
    return 0.0


def max_money_in_text(text: str) -> float:
    mx = 0.0
    for m in HAS_MONEY.finditer(text):
        chunk = m.group(0)
        num = re.search(r"([0-9,]+(?:\.[0-9]{1,2})?)", chunk)
        if num:
            v = _parse_amount(num.group(1))
            if 1 <= v < 99_999_999:
                mx = max(mx, v)
    return mx


def _bank_sender(sender: str) -> bool:
    s = (sender or "").upper().replace(" ", "")
    if not s or s == "?":
        return False
    if BANK_IN_SENDER.search(s):
        return True
    return bool(REAL_BANKS.search(s))


def is_bank_sms(text: str, sender: str = "") -> bool:
    if not text or len(text) < 10:
        return False
    if SCAM_BLOCK.search(text):
        return False
    if not HAS_MONEY.search(text):
        return False
    txn = (
        CREDIT_WORDS.search(text)
        or DEBIT_WORDS.search(text)
        or BANK_ACTION.search(text)
    )
    if not txn:
        return False
    if _bank_sender(sender):
        return True
    if REAL_BANKS.search(text) and txn:
        return True
    if re.search(r"avl\s*bal|available\s+bal", text, re.I) and (
        _bank_sender(sender) or REAL_BANKS.search(text)
    ):
        return True
    return False


def _sms_text(raw: Any) -> str:
    if isinstance(raw, str):
        return raw.strip()
    if isinstance(raw, dict):
        return str(
            raw.get("message") or raw.get("body") or raw.get("text") or raw.get("msg") or ""
        ).strip()
    return ""


def parse_sms_time(time_str: str, fb_key: str = "") -> int:
    if fb_key and re.match(r"^\d{10,}$", fb_key):
        n = int(fb_key)
        return n if n > 10**12 else n * 1000
    raw = (time_str or "").strip()
    if not raw:
        return 0
    m = re.match(
        r"^(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})(?:[,\s]+(\d{1,2}):(\d{2}))?",
        raw,
    )
    if m:
        y = int(m.group(3))
        if y < 100:
            y += 2000
        try:
            dt = datetime(
                y,
                int(m.group(2)),
                int(m.group(1)),
                int(m.group(4) or 0),
                int(m.group(5) or 0),
                tzinfo=IST,
            )
            return int(dt.timestamp() * 1000)
        except ValueError:
            pass
    try:
        return int(datetime.fromisoformat(raw.replace("Z", "+00:00")).timestamp() * 1000)
    except ValueError:
        return 0


def format_sms_when(ts: int, time_str: str) -> str:
    if ts > 0:
        return datetime.fromtimestamp(ts / 1000, tz=IST).strftime("%d/%m/%Y, %H:%M:%S")
    return (time_str or "").strip() or "—"


def _messages_as_dict(data: Any) -> dict[str, Any] | None:
    if isinstance(data, dict) and data:
        return data
    if isinstance(data, list):
        out: dict[str, Any] = {}
        for i, item in enumerate(data):
            if item is not None:
                out[str(i)] = item
        return out or None
    return None


def process_bank_messages(data: dict | list | None, days: int = 1) -> dict[str, Any]:
    data = _messages_as_dict(data)
    if not data:
        return {"bankSms": [], "maxBalance": 0, "maxTxn": 0, "bankSmsCount": 0}
    cutoff = int(datetime.now(tz=IST).timestamp() * 1000) - days * 86400000 if days > 0 else 0
    bank_sms: list[dict[str, Any]] = []
    for key, raw in data.items():
        text = _sms_text(raw)
        sender = str((raw or {}).get("sender") or (raw or {}).get("from") or "?")
        if not is_bank_sms(text, sender):
            continue
        time_str = str((raw or {}).get("dateTime") or (raw or {}).get("date") or "")
        ts = parse_sms_time(time_str, str(key))
        if cutoff and ts and ts < cutoff:
            continue
        avl = extract_avl_balance(text)
        txn_amt = extract_txn_amount(text)
        txn_type = "bank"
        if re.search(r"neft", text, re.I):
            txn_type = "NEFT"
        elif re.search(r"imps", text, re.I):
            txn_type = "IMPS"
        elif re.search(r"rtgs", text, re.I):
            txn_type = "RTGS"
        elif re.search(r"\bupi\b", text, re.I):
            txn_type = "UPI"
        elif CREDIT_WORDS.search(text):
            txn_type = "credit"
        elif DEBIT_WORDS.search(text):
            txn_type = "debit"
        bank_sms.append(
            {
                "text": text,
                "sender": sender,
                "time": time_str,
                "ts": ts,
                "avlAmount": avl,
                "txnAmount": txn_amt,
                "txnType": txn_type,
            }
        )
    bank_sms.sort(key=lambda x: x.get("ts") or 0, reverse=True)
    max_bal = max_txn = 0.0
    for x in bank_sms:
        max_bal = max(max_bal, x.get("avlAmount") or 0, 0.0)
        max_txn = max(max_txn, x.get("txnAmount") or 0, 0.0)
        if re.search(r"avl\s*bal", x["text"], re.I):
            max_bal = max(max_bal, max_money_in_text(x["text"]))
        else:
            max_txn = max(max_txn, max_money_in_text(x["text"]))
    return {
        "bankSms": bank_sms,
        "maxBalance": max_bal,
        "maxTxn": max_txn,
        "bankSmsCount": len(bank_sms),
    }


def device_peak_amount(row: dict[str, Any]) -> float:
    peak = max(float(row.get("maxBalance") or 0), float(row.get("maxTxn") or 0))
    for sms in row.get("bankSms") or []:
        peak = max(
            peak,
            float(sms.get("avlAmount") or 0),
            float(sms.get("txnAmount") or 0),
            max_money_in_text(sms.get("text") or ""),
        )
    return peak