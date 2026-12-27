# ──────────────────────────────────────────────────────────────
# Feedback / Live Support System (Livegram-style)
# Users message the bot → admins see it → admins reply back
# + AUTO-DELETE admin replies after a configurable timer
# + RESTRICTED content (anti-forward / anti-save)
#
# Adapted for this bot: a user's t.me save links, commands and
# /login steps (phone number, OTP, password) are NEVER forwarded
# as feedback. Only other private messages reach the admin chat.
# ──────────────────────────────────────────────────────────────

import asyncio
import html
import re

from pyrogram import Client, enums, filters
from pyrogram.errors import FloodWait, InputUserDeactivated, UserIsBlocked
from pyrogram.types import Message

from cantarella.admins import is_admin_user
from cantarella.session import LOGIN_STATE
from config import OWNER_ID
from database.db import db
from logger import LOGGER

logger = LOGGER(__name__)

_LINK_RE = re.compile(r"(?:https?://)?(?:t\.me|telegram\.me)/", re.IGNORECASE)


# ══════════════════ SETTINGS HELPERS ══════════════════
async def get_feedback_admin() -> int:
    doc = await db.get_feedback_settings()
    if doc.get("admin_chat_id"):
        return int(doc["admin_chat_id"])
    return int(OWNER_ID or 0)


async def is_feedback_enabled() -> bool:
    doc = await db.get_feedback_settings()
    return bool(doc.get("enabled", True))


async def get_auto_delete_timer() -> int:
    """Return auto-delete seconds. 0 = disabled."""
    doc = await db.get_feedback_settings()
    return int(doc.get("auto_delete_seconds", 0) or 0)


async def is_restrict_enabled() -> bool:
    """Return True if content protection is enabled."""
    doc = await db.get_feedback_settings()
    return bool(doc.get("restrict_content", False))


# ══════════════════ AUTO-DELETE HELPER ══════════════════
async def auto_delete_message(client: Client, chat_id: int, message_id: int, delay: int):
    """Wait `delay` seconds then delete the message.

    The timer lives in memory: if the bot restarts before it fires,
    that one reply is not auto-deleted.
    """
    await asyncio.sleep(delay)
    try:
        await client.delete_messages(chat_id, message_id)
        logger.info(f"[AutoDelete] Deleted msg {message_id} in chat {chat_id}")
    except Exception as e:
        logger.warning(f"[AutoDelete] Failed: {e}")


def _is_bot_input(message: Message) -> bool:
    """True for messages this bot already handles itself.

    Save links, commands and /login answers (phone, OTP, password)
    must never be forwarded to the admin chat as feedback.
    """
    user = message.from_user
    if user and user.id in LOGIN_STATE:
        return True
    text = message.text or message.caption or ""
    if text.startswith("/"):
        return True
    if text.strip().lower() == "❌ cancel":
        return True
    if _LINK_RE.search(text):
        return True
    return False


# ══════════════════ USER  →  ADMIN ══════════════════
@Client.on_message(filters.private & filters.incoming & ~filters.service, group=-3)
async def user_to_admin(client: Client, message: Message):
    user = message.from_user
    if not user or user.is_bot:
        return

    if _is_bot_input(message):
        return

    if await is_admin_user(user.id):
        return

    if await db.is_banned(user.id):
        return

    if not await is_feedback_enabled():
        return

    admin_chat = await get_feedback_admin()
    if not admin_chat:
        return

    name = f"{user.first_name or ''} {user.last_name or ''}".strip() or "Unknown"
    username = f"@{user.username}" if user.username else "N/A"
    dc = user.dc_id if user.dc_id else "N/A"

    header = (
        "<b>📩 ɴᴇᴡ ᴍᴇꜱꜱᴀɢᴇ ꜰʀᴏᴍ ᴜꜱᴇʀ</b>\n\n"
        f"<b>👤 ɴᴀᴍᴇ:</b> {html.escape(name)}\n"
        f"<b>🆔 ᴜꜱᴇʀ ɪᴅ:</b> <code>{user.id}</code>\n"
        f"<b>🔗 ᴜꜱᴇʀɴᴀᴍᴇ:</b> {html.escape(username)}\n"
        f"<b>🌎 ᴅᴄ:</b> {dc}\n\n"
        "<i>↩️ Reply to the message below to respond.</i>"
    )

    for attempt in (1, 2):
        try:
            await client.send_message(
                admin_chat, header, parse_mode=enums.ParseMode.HTML
            )
            forwarded = await message.forward(admin_chat)
            await db.save_feedback_map(forwarded.id, admin_chat, user.id)
            # No confirmation reply is sent to the user (silent delivery).
            return
        except FloodWait as e:
            if attempt == 2:
                logger.error(f"[Feedback] Forward flood-waited twice: {e}")
                return
            await asyncio.sleep(e.value)
        except Exception as e:
            logger.error(f"[Feedback] Forward failed: {e}")
            return


# ══════════════════ ADMIN  →  USER ══════════════════
@Client.on_message(
    (filters.private | filters.group) & filters.incoming & filters.reply
    & ~filters.service,
    group=-2,
)
async def admin_to_user(client: Client, message: Message):
    user = message.from_user
    if not user:
        return

    if message.text and message.text.startswith("/"):
        return

    if not await is_admin_user(user.id):
        return

    reply_to = message.reply_to_message
    if not reply_to:
        return

    target_user_id = await db.get_feedback_user(reply_to.id, message.chat.id)
    if not target_user_id:
        return

    auto_delete_secs = await get_auto_delete_timer()
    restrict = await is_restrict_enabled()

    try:
        try:
            if restrict:
                sent_to_user = await message.copy(
                    target_user_id, protect_content=True
                )
            else:
                sent_to_user = await message.copy(target_user_id)
        except TypeError:
            sent_to_user = await message.copy(target_user_id)

        if auto_delete_secs > 0:
            asyncio.create_task(
                auto_delete_message(
                    client, target_user_id, sent_to_user.id, auto_delete_secs
                )
            )

        parts = [f"<b>✅ Reply delivered to user <code>{target_user_id}</code></b>"]
        if restrict:
            parts.append("<b>🔒 Content:</b> <code>PROTECTED</code>")
        else:
            parts.append("<b>🔓 Content:</b> <code>Normal</code>")
        if auto_delete_secs > 0:
            parts.append(f"<b>🗑️ Auto-delete in:</b> <code>{auto_delete_secs}s</code>")

        confirm_msg = await message.reply_text(
            "\n".join(parts), quote=True, parse_mode=enums.ParseMode.HTML
        )
        asyncio.create_task(
            auto_delete_message(client, message.chat.id, confirm_msg.id, 8)
        )

    except UserIsBlocked:
        await message.reply_text("<b>❌ User has blocked the bot.</b>",
                                 parse_mode=enums.ParseMode.HTML)
    except InputUserDeactivated:
        await message.reply_text("<b>❌ User account is deactivated.</b>",
                                 parse_mode=enums.ParseMode.HTML)
    except FloodWait as e:
        await asyncio.sleep(e.value)
        await message.reply_text("<b>⚠️ Flood wait, try again.</b>",
                                 parse_mode=enums.ParseMode.HTML)
    except Exception as e:
        logger.error(f"[Feedback] Reply delivery failed: {e}")
        await message.reply_text(f"<b>❌ Failed to deliver: {html.escape(str(e))}</b>",
                                 parse_mode=enums.ParseMode.HTML)


# ══════════════════ MANAGEMENT COMMAND ══════════════════
@Client.on_message(filters.command("feedback") & filters.private & ~filters.service)
async def feedback_cmd(client: Client, message: Message):
    user = message.from_user
    if not user:
        return

    if not await is_admin_user(user.id):
        return await message.reply_text(
            "<b>❌ You are not authorized to use this command.</b>",
            parse_mode=enums.ParseMode.HTML,
        )

    args = message.command[1:]
    enabled = await is_feedback_enabled()
    admin_chat = await get_feedback_admin()

    if not args or args[0].lower() == "status":
        status = "✅ ᴏɴ" if enabled else "❌ ᴏꜰꜰ"
        return await message.reply_text(
            "<b>📢 ꜰᴇᴇᴅʙᴀᴄᴋ ꜱʏꜱᴛᴇᴍ</b>\n\n"
            f"<b>ꜱᴛᴀᴛᴜꜱ:</b> {status}\n"
            f"<b>ᴀᴅᴍɪɴ ᴄʜᴀᴛ:</b> <code>{admin_chat}</code>\n\n"
            "<b>ᴜꜱᴀɢᴇ:</b>\n"
            "• <code>/feedback on</code> — Enable\n"
            "• <code>/feedback off</code> — Disable\n"
            "• <code>/feedback set &lt;chat_id&gt;</code> — Set destination chat\n"
            "• <code>/feedback status</code> — Show current status\n\n"
            "<i>Users just send a normal message to the bot; "
            "reply to their forwarded message to answer. "
            "Save links and /login steps are never forwarded.</i>",
            parse_mode=enums.ParseMode.HTML,
        )

    cmd = args[0].lower()

    if cmd == "on":
        await db.set_feedback_setting("enabled", True)
        await message.reply_text("<b>✅ Feedback system enabled.</b>",
                                 parse_mode=enums.ParseMode.HTML)

    elif cmd == "off":
        await db.set_feedback_setting("enabled", False)
        await message.reply_text("<b>❌ Feedback system disabled.</b>",
                                 parse_mode=enums.ParseMode.HTML)

    elif cmd == "set":
        if len(args) < 2:
            return await message.reply_text(
                "<b>Usage:</b> <code>/feedback set &lt;chat_id&gt;</code>",
                parse_mode=enums.ParseMode.HTML,
            )
        # Accept a numeric ID, @username, or a t.me link, and prove
        # the bot can post there before saving.
        target = args[1].strip()
        for prefix in ("https://t.me/", "http://t.me/", "t.me/"):
            if target.lower().startswith(prefix):
                target = "@" + target[len(prefix):].strip("/")
                break
        try:
            target = int(target)
        except ValueError:
            pass
        try:
            chat = await client.get_chat(target)
            await client.send_message(
                chat.id,
                "✅ <b>Feedback chat connected.</b>\n"
                "<i>User messages will arrive here. Reply to a "
                "forwarded message to answer that user.</i>",
                parse_mode=enums.ParseMode.HTML,
            )
        except Exception:
            return await message.reply_text(
                "<b>❌ Bot cannot post in that chat.</b>\n\n"
                "<i>Add this bot as an admin (with post permission) "
                "there first, then send /feedback set again.</i>",
                parse_mode=enums.ParseMode.HTML,
            )
        await db.set_feedback_setting("admin_chat_id", chat.id)
        await message.reply_text(
            f"<b>✅ Admin chat set to <code>{chat.id}</code></b>",
            parse_mode=enums.ParseMode.HTML,
        )
    else:
        await message.reply_text(
            "<b>❓ Unknown option. Use /feedback for help.</b>",
            parse_mode=enums.ParseMode.HTML,
        )


# ══════════════════ AUTO-DELETE COMMAND ══════════════════
@Client.on_message(
    filters.command("livegram_autodelete") & filters.private & ~filters.service
)
async def livegram_autodelete_cmd(client: Client, message: Message):
    user = message.from_user
    if not user:
        return

    if not await is_admin_user(user.id):
        return await message.reply_text(
            "<b>❌ You are not authorized to use this command.</b>",
            parse_mode=enums.ParseMode.HTML,
        )

    args = message.command[1:]
    current = await get_auto_delete_timer()

    if not args:
        status = f"<code>{current}</code> seconds" if current > 0 else "❌ ᴅɪꜱᴀʙʟᴇᴅ"
        return await message.reply_text(
            "<b>🗑️ ᴀᴜᴛᴏ-ᴅᴇʟᴇᴛᴇ ꜱʏꜱᴛᴇᴍ</b>\n\n"
            f"<b>ᴄᴜʀʀᴇɴᴛ:</b> {status}\n\n"
            "<b>ᴜꜱᴀɢᴇ:</b>\n"
            "• <code>/livegram_autodelete &lt;seconds&gt;</code> — Set timer\n"
            "• <code>/livegram_autodelete off</code> — Disable auto-delete\n"
            "• <code>/livegram_autodelete</code> — Show current status\n\n"
            "<i>💡 When enabled, admin replies sent to users\n"
            "will auto-delete after the set time.</i>",
            parse_mode=enums.ParseMode.HTML,
        )

    cmd = args[0].lower()

    if cmd in ["off", "disable", "0"]:
        await db.set_feedback_setting("auto_delete_seconds", 0)
        return await message.reply_text(
            "<b>✅ Auto-delete DISABLED.</b>", parse_mode=enums.ParseMode.HTML
        )

    try:
        secs = int(cmd)
    except ValueError:
        return await message.reply_text(
            "<b>❌ Invalid input. Use a number or 'off'.</b>",
            parse_mode=enums.ParseMode.HTML,
        )
    if secs < 5:
        return await message.reply_text(
            "<b>❌ Minimum timer is 5 seconds.</b>",
            parse_mode=enums.ParseMode.HTML,
        )
    if secs > 86400:
        return await message.reply_text(
            "<b>❌ Maximum timer is 86400 seconds (24 hours).</b>",
            parse_mode=enums.ParseMode.HTML,
        )

    await db.set_feedback_setting("auto_delete_seconds", secs)
    await message.reply_text(
        f"<b>✅ Auto-delete timer set to <code>{secs}</code> seconds.</b>\n\n"
        f"<i>Admin replies will now auto-delete after {secs}s.</i>",
        parse_mode=enums.ParseMode.HTML,
    )


# ══════════════════ RESTRICT MESSAGE COMMAND ══════════════════
@Client.on_message(
    filters.command("livegram_rstrmsg") & filters.private & ~filters.service
)
async def livegram_rstrmsg_cmd(client: Client, message: Message):
    user = message.from_user
    if not user:
        return

    if not await is_admin_user(user.id):
        return await message.reply_text(
            "<b>❌ You are not authorized to use this command.</b>",
            parse_mode=enums.ParseMode.HTML,
        )

    args = message.command[1:]
    current = await is_restrict_enabled()

    if not args:
        status = "🔒 ᴏɴ (ᴘʀᴏᴛᴇᴄᴛᴇᴅ)" if current else "🔓 ᴏꜰꜰ (ɴᴏʀᴍᴀʟ)"
        return await message.reply_text(
            "<b>🔒 ʀᴇꜱᴛʀɪᴄᴛᴇᴅ ᴍᴇꜱꜱᴀɢᴇ ꜱʏꜱᴛᴇᴍ</b>\n\n"
            f"<b>ᴄᴜʀʀᴇɴᴛ:</b> {status}\n\n"
            "<b>ᴜꜱᴀɢᴇ:</b>\n"
            "• <code>/livegram_rstrmsg on</code> — Enable (users can't forward/save)\n"
            "• <code>/livegram_rstrmsg off</code> — Disable (normal)\n"
            "• <code>/livegram_rstrmsg</code> — Show current status\n\n"
            "<i>💡 When enabled, messages you send to users\n"
            "will be protected from forwarding &amp; saving.</i>",
            parse_mode=enums.ParseMode.HTML,
        )

    cmd = args[0].lower()

    if cmd in ["on", "enable", "true", "1"]:
        await db.set_feedback_setting("restrict_content", True)
        return await message.reply_text(
            "<b>🔒 Restricted message mode ENABLED.</b>\n\n"
            "<i>Users will NOT be able to forward, save, or copy\n"
            "the messages you send to them.</i>",
            parse_mode=enums.ParseMode.HTML,
        )

    elif cmd in ["off", "disable", "false", "0"]:
        await db.set_feedback_setting("restrict_content", False)
        return await message.reply_text(
            "<b>🔓 Restricted message mode DISABLED.</b>\n\n"
            "<i>Users can forward &amp; save messages normally.</i>",
            parse_mode=enums.ParseMode.HTML,
        )

    else:
        return await message.reply_text(
            "<b>❌ Invalid option.</b>\n\n"
            "<b>Usage:</b>\n"
            "• <code>/livegram_rstrmsg on</code>\n"
            "• <code>/livegram_rstrmsg off</code>",
            parse_mode=enums.ParseMode.HTML,
        )
