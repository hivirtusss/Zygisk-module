# Device manager Telegram bot (standalone)

Purane APK / Zygisk code se alag. Firebase panel par devices ko **clean** (real battery + real SMS) ya **dummy** (spoof + power off) karta hai, aur **online/offline** dikhata hai.

## Setup

```bash
cd device-manager-bot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# .env mein TELEGRAM_BOT_TOKEN aur ALLOWED_CHAT_IDS bharo — token git mein mat daalna
python bot.py
```

## Txt file format (bot ko bhejo)

```text
https://your-project-default-rtdb.firebaseio.com
AUTH=KEY-xxxx
DEVICES_PATH=devices
num-917439857849
```

- Pehli line: Firebase base URL (zaroori).
- `AUTH=`: optional `?auth=` for locked DB.
- `DEVICES_PATH=`: default `devices` — har device `{base}/{path}/{device_id}`.
- Baaki lines: optional device IDs. Khali = saari keys us path se.

## Buttons

| Action | Firebase patch |
|--------|----------------|
| **Clean device** | Listed IDs force clean; bina list = URL par sirf jahan `dummy`/`mode=dummy` → `mode=clean`, real battery/SMS, `power=on` |
| **Dummy device** | Sab targets → `mode=dummy`, dummy battery/SMS, `power=off` |
| **Online / Offline** | `last_seen` / `ts` / `online` se status (default 120s threshold) |

APK/module ko in fields ko padhna hoga: `mode`, `battery_source`, `sms_source`, `power`, `last_seen`.

## Security

Bot token chat mein share ho chuka ho to **BotFather se revoke + naya token** recommended.