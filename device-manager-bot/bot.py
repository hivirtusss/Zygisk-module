#!/usr/bin/env python3
"""Telegram bot: /set → txt (multi Firebase) → select panel → clean / status / clean tags."""
from __future__ import annotations

import asyncio
import logging
import os
from dataclasses import dataclass, field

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
from firebase_validate import PanelCheck, validate_panel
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
MAX_PANELS_VALIDATE = int(os.getenv("MAX_PANELS_VALIDATE", "250"))

AWAITING_TXT = "awaiting_txt"
PANELS_KEY = "panels"
CONFIG_KEY = "upload_config"
SELECTED_KEY = "selected_panel"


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
class StoredPanel:
    url: str
    auth: str | None
    label: str
    device_count: int | None = None


@dataclass
class Session:
    config: UploadConfig
    panels: list[StoredPanel] = field(default_factory=list)

    def firebase_at(self, index: int) -> FirebaseDevices:
        p = self.panels[index]
        path = self.config.devices_path or DEFAULT_DEVICES_PATH
        return FirebaseDevices(p.url, p.auth, path)


def _panel_select_menu(panels: list[StoredPanel]) -> InlineKeyboardMarkup:
    rows = []
    for i, p in enumerate(panels):
        cnt = f" ({p.device_count} dev)" if p.device_count is not None else ""
        rows.append(
            [
                InlineKeyboardButton(
                    f"{i + 1}) {p.label}{cnt}",
                    callback_data=f"sel:{i}",
                )
            ]
        )
    rows.append(
        [
            InlineKeyboardButton(
                "Clean ALL @ tags (sab Firebase)",
                callback_data="act:tagsall",
            )
        ]
    )
    return InlineKeyboardMarkup(rows)


def _action_menu(panel_index: int) -> InlineKeyboardMarkup:
    p = str(panel_index)
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("Clean device", callback_data=f"act:clean:{p}"),
            ],
            [
                InlineKeyboardButton("Clean ALL tags", callback_data=f"act:tags:{p}"),
            ],
            [
                InlineKeyboardButton("Online / Offline", callback_data=f"act:status:{p}"),
            ],
            [
                InlineKeyboardButton("← Firebase list", callback_data="nav:panels"),
            ],
        ]
    )


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not _allowed(update) or not update.message:
        return
    await update.message.reply_text(
        "**Firebase Panel Manager**\n\n"
        "**.txt bhejo** (merged bhi) — URLs auto fetch\n"
        "`/set` optional\n\n"
        "**Actions**\n"
        "• Clean device — real battery & SMS\n"
        "• Clean ALL tags — @ tags hatao, real device id\n"
        "• Online / Offline — live status\n"
        "• Sab Firebase — ek tap par saare panels",
        parse_mode="Markdown",
    )


async def cmd_set(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not _allowed(update) or not update.message:
        return
    context.chat_data[AWAITING_TXT] = True
    if context.args:
        text = " ".join(context.args)
        await _handle_txt_content(update, context, text)
        return
    await update.message.reply_text(
        "**.txt bhejo** — puri file / merged, URLs khud nikalenge",
        parse_mode="Markdown",
    )


async def _validate_panels_parallel(
    panels: list, path: str
) -> list[PanelCheck]:
    sem = asyncio.Semaphore(15)

    async def one(panel) -> PanelCheck:
        async with sem:
            async with httpx.AsyncClient(timeout=25.0) as client:
                return await validate_panel(client, panel.url, panel.auth, path)

    return list(await asyncio.gather(*[one(p) for p in panels]))


async def _finish_upload(
    context: ContextTypes.DEFAULT_TYPE,
    chat_id: int,
    status_msg,
    cfg: UploadConfig,
) -> None:
    path = cfg.devices_path or DEFAULT_DEVICES_PATH
    try:
        checks = await _validate_panels_parallel(cfg.panels, path)
    except Exception as e:
        log.exception("validate")
        await context.bot.send_message(chat_id, f"Check fail: {e}")
        return

    ok_checks = [c for c in checks if c.ok]
    bad = [c for c in checks if not c.ok]

    if not ok_checks:
        lines = ["Koi valid Firebase nahi.\n"]
        for c in bad[:8]:
            lines.append(f"• `{c.label}` — {c.detail}")
        await context.bot.send_message(chat_id, "\n".join(lines), parse_mode="Markdown")
        return

    stored = [
        StoredPanel(url=c.url, auth=c.auth, label=c.label, device_count=c.device_count)
        for c in ok_checks
    ]
    sess = Session(config=cfg, panels=stored)
    context.application.chat_data[chat_id][CONFIG_KEY] = sess
    context.application.chat_data[chat_id][AWAITING_TXT] = False

    msg = [f"**Added {len(ok_checks)} Firebase** ✓\n"]
    for i, c in enumerate(ok_checks, 1):
        cnt = f" · {c.device_count} dev" if c.device_count is not None else ""
        msg.append(f"**{i})** `{c.label}`{cnt}")
    if bad:
        msg.append(f"\nSkip: **{len(bad)}** invalid")
    msg.append("\nFirebase select karo:")
    body = "\n".join(msg)

    try:
        await status_msg.edit_text(
            body,
            parse_mode="Markdown",
            reply_markup=_panel_select_menu(stored),
        )
    except Exception:
        await context.bot.send_message(
            chat_id,
            body,
            parse_mode="Markdown",
            reply_markup=_panel_select_menu(stored),
        )


async def _handle_txt_content(
    update: Update, context: ContextTypes.DEFAULT_TYPE, text: str
) -> None:
    if not update.message or not update.effective_chat:
        return
    chat_id = update.effective_chat.id
    try:
        cfg = parse_txt(text)
    except ValueError as e:
        await update.message.reply_text(f"Parse error: {e}")
        return

    found = len(cfg.panels)
    truncated = ""
    if found > MAX_PANELS_VALIDATE:
        truncated = f"\n(pehle **{MAX_PANELS_VALIDATE}** check — total {found})"
        cfg.panels = cfg.panels[:MAX_PANELS_VALIDATE]

    status_msg = await update.message.reply_text(
        f"Found **{found}** Firebase URL — check ho rahi hain…{truncated}",
        parse_mode="Markdown",
    )
    context.chat_data[AWAITING_TXT] = False

    context.application.create_task(
        _finish_upload(context, chat_id, status_msg, cfg)
    )


async def on_document(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not _allowed(update) or not update.message or not update.message.document:
        return

    doc = update.message.document
    await update.message.reply_text("File read ho rahi hai…")

    tg_file = await doc.get_file()
    raw = bytes(await tg_file.download_as_bytearray())
    text = raw.decode("utf-8", errors="replace")
    context.chat_data[AWAITING_TXT] = True
    await _handle_txt_content(update, context, text)


async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not _allowed(update) or not update.message or not update.message.text:
        return
    text = update.message.text.strip()
    if text.startswith("/"):
        return
    low = text.lower()
    if "firebaseio" not in low and "firebasedatabase" not in low:
        return
    await _handle_txt_content(update, context, text)


async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    q = update.callback_query
    if not q or not q.data:
        return
    if not _allowed(update):
        await _deny(update)
        return
    await q.answer()

    sess: Session | None = context.chat_data.get(CONFIG_KEY)
    if not sess and not q.data.startswith("nav:"):
        await q.edit_message_text("Pehle `/set` → txt file bhejo.", parse_mode="Markdown")
        return

    data = q.data

    if data == "nav:panels":
        if not sess:
            return
        await q.edit_message_text(
            "Select which Firebase to manage:",
            reply_markup=_panel_select_menu(sess.panels),
        )
        return

    if data.startswith("sel:"):
        idx = int(data.split(":")[1])
        if not sess or idx < 0 or idx >= len(sess.panels):
            await q.answer("Invalid selection", show_alert=True)
            return
        context.chat_data[SELECTED_KEY] = idx
        p = sess.panels[idx]
        await q.edit_message_text(
            f"**{idx + 1}) {p.label}**\n`{p.url}`\n\nSelect operation:",
            parse_mode="Markdown",
            reply_markup=_action_menu(idx),
        )
        return

    if not data.startswith("act:") or not sess:
        return

    explicit = sess.config.device_ids

    if data == "act:tagsall":
        await q.edit_message_text("Sab Firebase par tags clean ho rahe hain…")
        try:
            total = 0
            summaries: list[str] = []
            async with httpx.AsyncClient() as client:
                for i, panel in enumerate(sess.panels):
                    fb = sess.firebase_at(i)
                    changed = await fb.clean_tags(client, explicit)
                    total += len(changed)
                    summaries.append(f"{i + 1}) {panel.label}: **{len(changed)}**")
            text = (
                f"**Clean ALL tags** — {len(sess.panels)} Firebase\n"
                f"Total devices: **{total}**\n"
                "Real SMS · real battery · real device id · no @ tag\n\n"
                + "\n".join(summaries)
            )
            await q.edit_message_text(
                text, parse_mode="Markdown", reply_markup=_panel_select_menu(sess.panels)
            )
        except Exception as e:
            log.exception("tagsall")
            await q.edit_message_text(
                f"Error: {e}", reply_markup=_panel_select_menu(sess.panels)
            )
        return

    parts = data.split(":")
    if len(parts) != 3:
        return
    _, action, idx_s = parts
    idx = int(idx_s)
    fb = sess.firebase_at(idx)
    panel = sess.panels[idx]

    await q.edit_message_text("Processing…")

    try:
        async with httpx.AsyncClient() as client:
            if action == "clean":
                changed = await fb.clean_dummy_devices(client, explicit)
                if not changed:
                    text = "Koi dummy device nahi mili — sab pehle se clean ho sakti hain."
                else:
                    text = (
                        f"**Clean device** — {panel.label}\n"
                        f"Real battery + real SMS ({len(changed)}):\n"
                        + "\n".join(f"• `{d}`" for d in changed[:45])
                    )
                    if len(changed) > 45:
                        text += f"\n…+{len(changed) - 45}"
            elif action == "tags":
                changed = await fb.clean_tags(client, explicit)
                text = (
                    f"**Clean ALL tags** — {panel.label}\n"
                    f"Har device: real SMS, real battery, real id, tags removed ({len(changed)}):\n"
                    + "\n".join(f"• `{d}`" for d in changed[:45])
                )
                if len(changed) > 45:
                    text += f"\n…+{len(changed) - 45}"
            elif action == "status":
                rows = await fb.status_report(client, explicit, ONLINE_THRESHOLD)
                if not rows:
                    text = "Koi device nahi mili."
                else:
                    on = sum(1 for _, st, _, _ in rows if st == "online")
                    off_pwr = sum(1 for _, _, _, pw in rows if pw == "OFF")
                    lines = [
                        f"`{did}` {st} | power {pw} | {mode}"
                        for did, st, mode, pw in rows[:40]
                    ]
                    text = (
                        f"**Online / Offline** — {panel.label}\n"
                        f"Live: {on} online | Power OFF: {off_pwr} | Total: {len(rows)}\n\n"
                        + "\n".join(lines)
                    )
                    if len(rows) > 40:
                        text += f"\n…+{len(rows) - 40}"
            else:
                text = "Unknown action."

        await q.edit_message_text(
            text, parse_mode="Markdown", reply_markup=_action_menu(idx)
        )
    except httpx.HTTPError as e:
        log.exception("firebase")
        await q.edit_message_text(
            f"Firebase error: {e}\n",
            reply_markup=_action_menu(idx),
        )


async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    log.exception("handler error: %s", context.error)
    chat = getattr(update, "effective_chat", None)
    if chat and context.error:
        try:
            await context.bot.send_message(
                chat.id, f"Error: {context.error}"
            )
        except Exception:
            pass


def main() -> None:
    if not TOKEN:
        raise SystemExit("Set TELEGRAM_BOT_TOKEN in .env")
    app = (
        Application.builder()
        .token(TOKEN)
        .connect_timeout(60)
        .read_timeout(60)
        .write_timeout(60)
        .get_updates_read_timeout(90)
        .build()
    )
    app.add_error_handler(on_error)
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_start))
    app.add_handler(CommandHandler("set", cmd_set))
    app.add_handler(MessageHandler(filters.Document.ALL, on_document))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, on_text)
    )
    app.add_handler(CallbackQueryHandler(on_callback))
    log.info("Bot starting (allowed chats: %s)", ALLOWED or "ALL")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()