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

## Use (Telegram)

1. `/set`
2. `.txt` upload — **har line = ek Firebase URL** (invalid skip, valid count)
3. Numbered list se Firebase choose (screenshot jaisa select)
4. **Clean device** | **Clean @ tags** | **Online / Offline**

## Txt file format

```text
https://panel1-default-rtdb.firebaseio.com
https://panel2-default-rtdb.firebaseio.com|KEY-optional-per-line
AUTH=KEY-global-for-next-lines
DEVICES_PATH=devices
```

Optional device ID lines (limit actions to those IDs only).

## Actions

| Action | Kaam |
|--------|------|
| **Clean device** | Dummy → clean, real battery/SMS, power on |
| **Clean @ tags** | Saari devices par tag fields null + clean mode |
| **Online / Offline** | Live online + power ON/OFF column |

APK/module ko in fields ko padhna hoga: `mode`, `battery_source`, `sms_source`, `power`, `last_seen`.

## Security

Bot token chat mein share ho chuka ho to **BotFather se revoke + naya token** recommended.