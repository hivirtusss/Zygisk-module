#!/usr/bin/env python3
"""Telegram bot: upload .txt with Firebase URL → Clean / Dummy devices."""
from __future__ import annotations

import logging
import os
from dataclasses import dataclass

import httpx
from dotenv import load_dotenv
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from firebase_client import FirebaseDevices
from txt_parser import UploadConfig, parse_txt

load_dotenv()

logging.basicConfig(
    format="%(asctime)s %(name)s %(levelname)s %(message)s",
    level=logging.INFO,
)
log = logging.getLogger("device-manager-bot")

ALLOWED = {
    int(x.strip())
    for x in os.getenv("ALLOWED_CHAT_IDS", "").split(",")
    if x.strip().isdigit()
}
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
ONLINE_THRESHOLD = int(os.getenv("ONLINE_THRESHOLD_SEC", "120"))
DEFAULT_DEVICES_PATH = os.getenv("DEVICES_PATH", "devices").strip("/") or "devices"

SESSION_KEY = "upload_config"


def _allowed(update: Update) -> bool:
    chat = update.effective_chat
    if chat is None:
        return False
    if not ALLOWED:
        return True
    return chat.id in ALLOWED


async def _deny(update: Update) -> None:
    if update.message:
        await update.message.reply_text("Unauthorized chat.")
    elif update.callback_query:
        await update.callback_query.answer("Unauthorized.", show_alert=True)


@dataclass
class Session:
    config: UploadConfig

    def firebase(self) -> FirebaseDevices:
        path = self.config.devices_path or DEFAULT_DEVICES_PATH
        return FirebaseDevices(self.config.firebase_url, self.config.auth, path)


def _menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("Clean device", callback_data="act:clean"),
                InlineKeyboardButton("Dummy device", callback_data="act:dummy"),
            ],
            [
                InlineKeyboardButton("Online / Offline", callback_data="act:status"),
            ],
        ]
    )


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not _allowed(update):
        await _deny(update)
        return
    await update.message.reply_text(
        "Device manager bot\n\n"
        "Send a .txt file with your Firebase panel URL.\n\n"
        "Example:\n"
        "```\n"
        "https://your-project-default-rtdb.firebaseio.com\n"
        "AUTH=KEY-xxxx  (optional)\n"
        "DEVICES_PATH=devices  (optional)\n"
        "device-id-1  (optional lines)\n"
        "```\n\n"
        "Then pick:\n"
        "• Clean device — URL par jo dummy hain, real battery + real SMS (clean mode)\n"
        "• Dummy device — off + dummy battery/SMS\n"
        "• Online / Offline — live status\n",
        parse_mode="Markdown",
    )


async def on_document(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not _allowed(update) or not update.message or not update.message.document:
        return
    doc = update.message.document
    name = (doc.file_name or "").lower()
    if not name.endswith(".txt"):
        await update.message.reply_text("Sirf .txt file bhejo.")
        return
    tg = doc.get_file()
    raw = await tg.download_as_bytearray()
    try:
        cfg = parse_txt(raw.decode("utf-8", errors="replace"))
    except ValueError as e:
        await update.message.reply_text(f"Txt parse error: {e}")
        return

    context.chat_data[SESSION_KEY] = Session(config=cfg)
    ids = cfg.device_ids
    extra = f"\nDevice lines: {len(ids)}" if ids else "\n(No device IDs — poora `devices` path use hoga)"
    await update.message.reply_text(
        f"Loaded panel:\n`{cfg.firebase_url}`\n"
        f"Path: `{cfg.devices_path or DEFAULT_DEVICES_PATH}`"
        f"{extra}\n\nChoose action:",
        parse_mode="Markdown",
        reply_markup=_menu(),
    )


async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    q = update.callback_query
    if not q or not q.data:
        return
    if not _allowed(update):
        await _deny(update)
        return
    await q.answer()

    sess: Session | None = context.chat_data.get(SESSION_KEY)
    if not sess:
        await q.edit_message_text("Pehle .txt file bhejo (Firebase URL).")
        return

    action = q.data.split(":", 1)[-1]
    fb = sess.firebase()
    explicit = sess.config.device_ids

    await q.edit_message_text("Processing…")

    try:
        async with httpx.AsyncClient() as client:
            if action == "clean":
                changed = await fb.clean_dummy_devices(client, explicit)
                if not changed:
                    text = "Koi dummy device nahi mili (ya list khali)."
                else:
                    text = (
                        f"Clean done ({len(changed)}):\n"
                        + "\n".join(f"• `{d}` → real battery, real SMS, power on" for d in changed[:40])
                    )
                    if len(changed) > 40:
                        text += f"\n… +{len(changed) - 40} more"
            elif action == "dummy":
                changed = await fb.make_dummy_devices(client, explicit)
                if not changed:
                    text = "Koi device patch nahi hui — URL / path check karo."
                else:
                    text = (
                        f"Dummy done ({len(changed)}):\n"
                        + "\n".join(f"• `{d}` → dummy battery/SMS, power off" for d in changed[:40])
                    )
                    if len(changed) > 40:
                        text += f"\n… +{len(changed) - 40} more"
            elif action == "status":
                rows = await fb.status_report(client, explicit, ONLINE_THRESHOLD)
                if not rows:
                    text = "Koi device nahi mili."
                else:
                    on = sum(1 for _, st, _ in rows if st == "online")
                    lines = [
                        f"`{did}` — {st.upper()} ({mode})"
                        for did, st, mode in rows[:50]
                    ]
                    text = f"Status ({on} online / {len(rows)} total):\n" + "\n".join(lines)
                    if len(rows) > 50:
                        text += f"\n… +{len(rows) - 50} more"
            else:
                text = "Unknown action."
    except httpx.HTTPError as e:
        log.exception("firebase")
        text = f"Firebase HTTP error: {e}"
    except Exception as e:
        log.exception("action")
        text = f"Error: {e}"

    await q.edit_message_text(text, parse_mode="Markdown", reply_markup=_menu())


def main() -> None:
    if not TOKEN:
        raise SystemExit("Set TELEGRAM_BOT_TOKEN in .env")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_start))
    app.add_handler(MessageHandler(filters.Document.ALL, on_document))
    app.add_handler(CallbackQueryHandler(on_callback))
    log.info("Bot starting (allowed chats: %s)", ALLOWED or "ALL")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()