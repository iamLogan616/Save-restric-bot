# cantarella
# Don't Remove Credit
# Telegram Channel @cantarellabots

from pyrogram import Client, filters
from pyrogram.types import Message
from database.db import db
from config import ADMINS, DB_URI, OWNER_ID
from cantarella.admins import admin_filter, is_env_admin, is_owner, owner_filter

@Client.on_message(filters.command("ban") & admin_filter)
async def ban(client: Client, message: Message):
    if len(message.command) < 2:
        return await message.reply_text("**Usage:** `/ban user_id`")
    try:
        user_id = int(message.command[1])
        await db.ban_user(user_id)
        await message.reply_text(f"**User {user_id} Banned Successfully 🚫**")
    except:
        await message.reply_text("Error banning user.")

@Client.on_message(filters.command("unban") & admin_filter)
async def unban(client: Client, message: Message):
    if len(message.command) < 2:
        return await message.reply_text("**Usage:** `/unban user_id`")
    try:
        user_id = int(message.command[1])
        await db.unban_user(user_id)
        await message.reply_text(f"**User {user_id} Unbanned Successfully ✅**")
    except:
        await message.reply_text("Error unbanning user.")
# cantarella
# Don't Remove Credit
# Telegram Channel @cantarellabots

@Client.on_message(filters.command("set_dump") & admin_filter)
async def set_dump(client: Client, message: Message):
    if len(message.command) < 3:
        return await message.reply_text("**Usage:** `/set_dump user_id chat_id`")
    try:
        user_id = int(message.command[1])
        chat_id = int(message.command[2])
        await db.set_dump_chat(user_id, chat_id)
        await message.reply_text(f"**Dump chat set for user {user_id}.**")
    except:
        await message.reply_text("Error setting dump chat.")

@Client.on_message(filters.command("dblink") & owner_filter)
async def dblink(client: Client, message: Message):
    await message.reply_text(f"**DB URI:** `{DB_URI}`")

@Client.on_message(filters.command(["add_unsubscribe", "del_unsubscribe"]) & admin_filter)
async def manage_force_subscribe(client: Client, message: Message):
    await message.reply_text("Force Subscribe management feature is coming soon.")

# cantarella
# Don't Remove Credit
# Telegram Channel @cantarellabots


# ======================================================
# /addadmin, /deladmin, /admins - owner only.
# Admins added here are stored in MongoDB and get every admin
# command (ban, broadcast, premium, feedback, ...).
# ======================================================
@Client.on_message(filters.command("addadmin") & owner_filter)
async def add_admin_command(client, message: Message):
    if len(message.command) != 2 or not message.command[1].isdigit():
        return await message.reply_text("Usage: <code>/addadmin {user_id}</code>")
    user_id = int(message.command[1])
    if is_owner(user_id) or is_env_admin(user_id):
        return await message.reply_text(
            f"ℹ️ User <code>{user_id}</code> is already an admin (env ADMINS)."
        )
    if await db.is_db_admin(user_id):
        return await message.reply_text(
            f"ℹ️ User <code>{user_id}</code> is already an admin."
        )
    success = await db.add_db_admin(user_id, added_by=message.from_user.id)
    if success:
        await message.reply_text(f"✅ User <code>{user_id}</code> added as admin.")
        try:
            await client.send_message(
                user_id,
                "✅ <b>You are now an admin of this bot.</b>",
            )
        except Exception:
            pass
    else:
        await message.reply_text(f"❌ Failed to add admin <code>{user_id}</code>.")

@Client.on_message(filters.command("deladmin") & owner_filter)
async def del_admin_command(client, message: Message):
    if len(message.command) != 2 or not message.command[1].isdigit():
        return await message.reply_text("Usage: <code>/deladmin {user_id}</code>")
    user_id = int(message.command[1])
    if is_owner(user_id) or is_env_admin(user_id):
        return await message.reply_text(
            f"❌ User <code>{user_id}</code> is an env admin. "
            "Remove them from the ADMINS env variable to revoke access."
        )
    success = await db.remove_db_admin(user_id)
    if success:
        await message.reply_text(f"✅ User <code>{user_id}</code> removed from admins.")
    else:
        await message.reply_text(f"❌ User <code>{user_id}</code> is not a bot admin.")

@Client.on_message(filters.command("admins") & owner_filter)
async def list_admins_command(client, message: Message):
    db_admins = await db.list_db_admins()
    lines = ["<b>👑 Owner:</b>", f"<code>{OWNER_ID}</code>", "",
             "<b>⚙️ Env Admins (ADMINS):</b>"]
    lines += [f"<code>{uid}</code>" for uid in ADMINS] or ["None"]
    lines += ["", "<b>🤖 Bot Admins (/addadmin):</b>"]
    lines += [f"<code>{uid}</code>" for uid in db_admins] or ["None"]
    await message.reply_text("\n".join(lines))
