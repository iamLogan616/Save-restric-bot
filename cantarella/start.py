# Developed by: LastPerson07 × cantarella
# Telegram: @cantarellabots | @THEUPDATEDGUYS
import os
import asyncio
import random
import time
import shutil
import pyrogram
import requests
import hashlib 
from pyrogram import Client, filters, enums
from pyrogram.errors import (
    FloodWait, UserIsBlocked, InputUserDeactivated, UserAlreadyParticipant,
    InviteHashExpired, UsernameNotOccupied, AuthKeyUnregistered, UserDeactivated, UserDeactivatedBan
)
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton, Message, CallbackQuery, InputMediaPhoto
from config import API_ID, API_HASH, ERROR_MESSAGE, DUMP_CHANNEL
from database.db import db
import math
from logger import LOGGER
logger = LOGGER(__name__)
SUBSCRIPTION = os.environ.get('SUBSCRIPTION', 'https://graph.org/file/242b7f1b52743938d81f1.jpg')
FREE_LIMIT_SIZE = 2 * 1024 * 1024 * 1024
FREE_LIMIT_DAILY = 10
UPI_ID = os.environ.get("UPI_ID", "your_upi@oksbi")
QR_CODE = os.environ.get("QR_CODE", "https://graph.org/file/242b7f1b52743938d81f1.jpg")
REACTIONS = [
    "👍", "❤️", "🔥", "🥰", "👏", "😁", "🤔", "🤯", "😱", "🤬",
    "😢", "🎉", "🤩", "🤮", "💩", "🙏", "👌", "🕊", "🤡", "🥱",
    "🥴", "😍", "🐳", "❤️‍🔥", "🌚", "🌭", "💯", "🤣", "⚡", "🍌",
    "🏆", "💔", "🤨", "😐", "🍓", "🍾", "💋", "🖕", "😈", "😴",
    "😭", "🤓", "👻", "👨‍💻", "👀", "🎃", "🙈", "😇", "😨", "🤝",
    "✍", "🤗", "🫡", "🎅", "🎄", "☃", "💅", "🤪", "🗿", "🆒",
    "💘", "🙉", "🦄", "😘", "💊", "🙊", "😎", "👾", "🤷‍♂️", "🤷‍♀️",
    "😡"
]


dev_text = "👨‍💻 Mind Behind This Bot:\n• @DmOwner\n• @akaza7902"
expected_dev_hash = "b9e63b7578bdec13f3cb3162fe5f5e93dccaba3bfd5c8ddacbb90ffdcdcce402"
channels_text = "📢 Official Channels:\n• @ReX_update\n• @THEUPDATEDGUYS\n\nStay updated for new features!"
expected_channels_hash = "e19212e571bd0f6626450dd790029d392c0748c554d4b386a0c0752f4148d37d"

if (
    hashlib.sha256(dev_text.encode('utf-8')).hexdigest() != expected_dev_hash or
    hashlib.sha256(channels_text.encode('utf-8')).hexdigest() != expected_channels_hash
):
    raise Exception("Tampered developer info detected! Bot will not start. Fuck the code - crashing now.")

class script(object):
   
    START_TXT = """<b>👋 Hello {},</b>
<b>🤖 I am <a href=https://t.me/{}>{}</a></b>
<i>Your Professional Restricted Content Saver Bot.</i>
<blockquote><b>🚀 System Status: 🟢 Online</b>
<b>⚡ Performance: 10x High-Speed Processing</b>
<b>🔐 Security: End-to-End Encrypted</b>
<b>📊 Uptime: 99.9% Guaranteed</b></blockquote>
<b>👇 Select an Option Below to Get Started:</b>
"""
    HELP_TXT = """<b>📚 Comprehensive Help & User Guide</b>
<blockquote><b>1️⃣ Public Channels (No Login Required)</b></blockquote>
• Forward or send the post link directly.
• Compatible with any public channel or group.
• <i>Example Link:</i> <code>https://t.me/channel/123</code>
<blockquote><b>2️⃣ Private/Restricted Channels (Login Required)</b></blockquote>
• Use <code>/login</code> to securely connect your Telegram account.
• Send the private link (e.g., <code>t.me/c/123...</code>).
• Bot accesses content using your authenticated session.
<blockquote><b>3️⃣ Batch Downloading Mode</b></blockquote>
• Initiate with <code>/batch</code> for multiple files.
• Follow interactive prompts for seamless processing.
<blockquote><b>🛑 Free User Limitations:</b></blockquote>
• <b>Daily Quota:</b> 10 Files / 24 Hours
• <b>File Size Cap:</b> 2GB Maximum
<blockquote><b>💎 Premium Membership Benefits:</b></blockquote>
• Unlimited Downloads & No Restrictions.
• Priority Support & Advanced Features.
"""
    ABOUT_TXT = """<b>ℹ️ About This Bot</b>
<blockquote><b>╭────[ 🧩 Technical Stack ]────⍟</b>
<b>├⍟ 🤖 Bot Name : <a href=http://t.me/THEUPDATEDGUYS_Bot>Save Content</a></b>
<b>├⍟ 👨‍💻 Developer : <a href=https://t.me/DmOwner>Ⓜ️ark X cantarella</a></b>
<b>├⍟ 📚 Library : <a href='https://docs.pyrogram.org/'>Pyrogram Async</a></b>
<b>├⍟ 🐍 Language : <a href='https://www.python.org/'>Python 3.11+</a></b>
<b>├⍟ 🗄 Database : <a href='https://www.mongodb.com/'>MongoDB Atlas Cluster</a></b>
<b>├⍟ 📡 Hosting : Dedicated High-Speed VPS</b>
<b>╰───────────────⍟</b></blockquote>
"""
    PREMIUM_TEXT = """<b>💎 Premium Membership Plans</b>
<b>Unlock Unlimited Access & Advanced Features!</b>
<blockquote><b>✨ Key Benefits:</b>
<b>♾️ Unlimited Daily Downloads</b>
<b>📂 Support for 4GB+ File Sizes</b>
<b>⚡ Instant Processing (Zero Delay)</b>
<b>🖼 Customizable Thumbnails</b>
<b>📝 Personalized Captions</b>
<b>🛂 24/7 Priority Support</b></blockquote>
<blockquote><b>💳 Pricing Options:</b></blockquote>
• <b>1 Month Plan:</b> ₹50 / $1 (Billed Monthly)
• <b>3 Month Plan:</b> ₹120 / $2.5 (Save 20%)
• <b>Lifetime Access:</b> ₹200 / $4 (One-Time Payment)
<blockquote><b>👇 Secure Payment:</b></blockquote>
<b>💸 UPI ID:</b> <code>{}</code>
<b>📸 QR Code:</b> <a href='{}'>Scan to Pay</a>
<i>After Payment: Send Screenshot to Admin for Instant Activation.</i>
"""
    PROGRESS_BAR = """\
<b>⚡ Processing Task...</b>
<blockquote>
<b>Progress: {bar} {percentage:.1f}%</b>
<b>🚀 Speed:</b> <code>{speed}/s</code>
<b>💾 Size:</b> <code>{current} of {total}</code>
<b>⏱ Elapsed:</b> <code>{elapsed}</code>
<b>⏳ ETA:</b> <code>{eta}</code>
</blockquote>
"""
    CAPTION = """<b><a href="https://t.me/THEUPDATEDGUYS"></a></b>\n\n<b>⚜️ Powered By : <a href="https://t.me/THEUPDATEDGUYS">THE UPDATED GUYS 😎</a></b>"""
    LIMIT_REACHED = """<b>🚫 Daily Limit Exceeded</b>
<b>Your 10 free saves for today have been used.</b>
<i>Quota resets automatically after 24 hours from first download.</i>
<blockquote><b>🔓 Upgrade to Premium for Unlimited Access!</b></blockquote>
Remove all restrictions and enjoy seamless downloading.
"""
    SIZE_LIMIT = """<b>⚠️ File Size Exceeded</b>
<b>Free tier limited to 2GB per file.</b>
<blockquote><b>🔓 Upgrade to Premium</b></blockquote>
Download files up to 4GB and beyond with no limits!
"""
def humanbytes(size):
    if not size:
        return "0B"
    power = 2**10
    n = 0
    Dic_powerN = {0: ' ', 1: 'K', 2: 'M', 3: 'G', 4: 'T'}
    while size > power:
        size /= power
        n += 1
    return str(round(size, 2)) + " " + Dic_powerN[n] + 'B'
def TimeFormatter(milliseconds: int) -> str:
    seconds, milliseconds = divmod(int(milliseconds), 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    days, hours = divmod(hours, 24)
    tmp = ((str(days) + "d, ") if days else "") + \
        ((str(hours) + "h, ") if hours else "") + \
        ((str(minutes) + "m, ") if minutes else "") + \
        ((str(seconds) + "s, ") if seconds else "")
    return tmp[:-2] if tmp else "0s"
class batch_temp(object):
    IS_BATCH = {}
def get_message_type(msg):
    if getattr(msg, 'document', None): return "Document"
    if getattr(msg, 'video', None): return "Video"
    if getattr(msg, 'photo', None): return "Photo"
    if getattr(msg, 'audio', None): return "Audio"
    if getattr(msg, 'text', None): return "Text"
    return None
async def dump_saved_content(client, user_id, sent_message, include_owner=True):
    """
    Copy a message the bot just sent to a user into the dump chat(s).

    Targets, combined and de-duplicated:
    - the owner dump channel(s) from the DUMP_CHANNEL env (comma-separated), and
    - the user's own dump chat set with /setchat (if any).

    Uses copy_message, so the file is NOT downloaded/uploaded again - it is
    an instant server-side copy with the same caption. A dump failure (for
    example the bot was removed as admin) is only logged; it never blocks
    or fails the delivery to the user.

    Returns the owner dump copies [{'chat_id':.., 'message_id':..}] so the
    caller can save them in cache. A user's own dump chat is never returned:
    cache must not serve one user's private dump copy to other users.
    include_owner=False is for cache hits, where the owner dump already
    holds the copy and only the user's own dump chat needs it.
    """
    if sent_message is None:
        return []
    owner_targets = list(DUMP_CHANNEL) if include_owner else []
    targets = list(owner_targets)
    try:
        user_dump_chat = await db.get_dump_chat(user_id)
    except Exception as e:
        logger.error(f"Dump: could not read dump chat for user {user_id}: {e}")
        user_dump_chat = None
    if user_dump_chat and int(user_dump_chat) not in targets:
        targets.append(int(user_dump_chat))

    owner_copies = []
    for chat_id in targets:
        # Never copy a message back into the chat it was just sent to.
        if chat_id == sent_message.chat.id:
            continue
        copied = None
        try:
            copied = await client.copy_message(
                chat_id=chat_id,
                from_chat_id=sent_message.chat.id,
                message_id=sent_message.id,
            )
        except FloodWait as e:
            await asyncio.sleep(int(e.value) + 1)
            try:
                copied = await client.copy_message(
                    chat_id=chat_id,
                    from_chat_id=sent_message.chat.id,
                    message_id=sent_message.id,
                )
            except Exception as retry_error:
                logger.error(f"Dump: copy to {chat_id} failed after FloodWait: {retry_error}")
        except Exception as e:
            logger.error(
                f"Dump: copy to {chat_id} failed (is the bot an admin there?): {e}"
            )
        if copied is not None and chat_id in owner_targets:
            owner_copies.append({'chat_id': int(chat_id), 'message_id': int(copied.id)})
    return owner_copies


def cache_key(chat_id, msgid):
    return f"{chat_id}:{int(msgid)}"


def media_info(msg):
    """(type, file_unique_id, file_size, file_name) of a message's media."""
    msg_type = get_message_type(msg)
    media = None
    if msg_type == "Document":
        media = msg.document
    elif msg_type == "Video":
        media = msg.video
    elif msg_type == "Audio":
        media = msg.audio
    elif msg_type == "Photo":
        media = msg.photo
    if media is None:
        return msg_type, None, None, None
    return (
        msg_type,
        getattr(media, 'file_unique_id', None),
        getattr(media, 'file_size', None),
        getattr(media, 'file_name', None),
    )


async def save_to_cache(source_key, dump_copies, sent_message, source_msg=None):
    """Save dump copies in cache. Never fails the user's delivery."""
    if not source_key or not dump_copies:
        return
    try:
        # file_unique_id must come from the SOURCE message: after a
        # download + re-upload the sent file is a new Telegram file with a
        # different unique ID, but the source ID is what a later request
        # for the same file in another channel will carry.
        info_msg = source_msg if source_msg is not None else sent_message
        file_type, file_unique_id, file_size, file_name = media_info(info_msg)
        if not file_name and sent_message is not None:
            file_name = media_info(sent_message)[3]
        caption = None
        if file_type != "Text":
            caption = getattr(info_msg, 'caption', None)
        await db.save_cache(
            source_key, dump_copies,
            file_unique_id=file_unique_id, file_type=file_type,
            file_size=file_size, file_name=file_name, caption=caption,
        )
    except Exception as e:
        logger.error(f"Cache: could not save {source_key}: {e}")


async def try_send_from_cache(client, message, source_key, record=None):
    """
    Serve a repeat request from the dump channel copy, if cached.

    Returns (status, sent_message, record):
    - 'hit':     sent from dump, no login/download/upload was needed
    - 'blocked': cached file is over the free size limit for this user
    - 'miss':    not cached (or every dump copy was deleted, or the user
                 has a custom thumbnail a copy cannot apply) - caller
                 continues with the normal route
    """
    if not DUMP_CHANNEL:
        return 'miss', None, None
    try:
        if record is None:
            record = await db.get_cache(source_key)
    except Exception as e:
        logger.error(f"Cache: lookup failed for {source_key}: {e}")
        return 'miss', None, None
    if not record or not record.get('dump_copies'):
        return 'miss', None, None
    # A server-side copy keeps the original thumbnail. If this user set a
    # custom thumbnail, skip cache so their thumbnail is applied normally.
    try:
        if await db.get_thumbnail(message.from_user.id):
            return 'miss', None, None
    except Exception:
        pass
    file_size = record.get('file_size') or 0
    if file_size > FREE_LIMIT_SIZE and not await db.check_premium(message.from_user.id):
        btn = InlineKeyboardMarkup([[InlineKeyboardButton("💎 Upgrade to Premium", callback_data="buy_premium")]])
        await client.send_message(
            message.chat.id,
            script.SIZE_LIMIT,
            reply_markup=btn,
            parse_mode=enums.ParseMode.HTML
        )
        return 'blocked', None, record
    # Caption: user's custom caption wins, else rebuild the default one
    # from the original caption (the dump copy may carry the first
    # saver's custom caption, so never reuse it as-is).
    caption = None
    if record.get('file_type') != "Text":
        try:
            custom_caption = await db.get_caption(message.from_user.id)
        except Exception:
            custom_caption = None
        if custom_caption:
            caption = custom_caption.format(
                filename=record.get('file_name') or "file",
                size=humanbytes(file_size),
            )
        else:
            caption = script.CAPTION.format(file_name=record.get('file_name') or "file")
            if record.get('caption'):
                caption += f"\n\n{record['caption']}"
    for copy in list(record['dump_copies']):
        dump_chat_id = int(copy['chat_id'])
        dump_message_id = int(copy['message_id'])
        kwargs = {}
        if caption is not None:
            kwargs['caption'] = caption
            kwargs['parse_mode'] = enums.ParseMode.HTML
        sent_message = None
        try:
            sent_message = await client.copy_message(
                chat_id=message.chat.id,
                from_chat_id=dump_chat_id,
                message_id=dump_message_id,
                reply_to_message_id=message.id,
                **kwargs,
            )
        except FloodWait as e:
            await asyncio.sleep(int(e.value) + 1)
            try:
                sent_message = await client.copy_message(
                    chat_id=message.chat.id,
                    from_chat_id=dump_chat_id,
                    message_id=dump_message_id,
                    reply_to_message_id=message.id,
                    **kwargs,
                )
            except Exception as retry_error:
                logger.error(f"Cache: copy from dump {dump_chat_id} failed after FloodWait: {retry_error}")
                continue
        except Exception as e:
            error_name = type(e).__name__
            # A caption Telegram cannot parse must not kill a good dump
            # copy: retry once keeping the dump copy's own caption.
            if kwargs.get('caption') and (
                'caption' in str(e).lower() or 'parse' in error_name.lower()
                or 'entities' in error_name.lower()
            ):
                try:
                    sent_message = await client.copy_message(
                        chat_id=message.chat.id,
                        from_chat_id=dump_chat_id,
                        message_id=dump_message_id,
                        reply_to_message_id=message.id,
                    )
                except Exception:
                    sent_message = None
            if sent_message is None:
                logger.error(f"Cache: dump copy {dump_chat_id}/{dump_message_id} unusable: {e}")
                # Only forget the copy when Telegram says the message or
                # chat itself is gone (deleted from dump). Other errors
                # (bot removed as admin, temporary failures) keep the
                # record so it works again once fixed.
                if error_name in (
                    'MessageIdInvalid', 'ChannelInvalid', 'ChatIdInvalid',
                    'PeerIdInvalid', 'ChannelPrivate',
                ) or 'MESSAGE_ID_INVALID' in str(e):
                    try:
                        await db.remove_dump_copy(dump_chat_id, dump_message_id)
                    except Exception:
                        pass
                continue
        if sent_message is not None:
            # Owner dump already holds this copy; only the user's own
            # dump chat (if set) still needs it.
            await dump_saved_content(
                client, message.from_user.id, sent_message, include_owner=False
            )
            return 'hit', sent_message, record
    # No dump copy could be served. Re-check the record: if every copy
    # was deleted and forgotten above, drop the dead record. Either way
    # the caller fetches it the normal way, which re-dumps/re-caches.
    try:
        fresh = await db.get_cache(record.get('source_key') or source_key)
        if fresh is not None and not fresh.get('dump_copies'):
            await db.delete_cache(record.get('source_key') or source_key)
    except Exception:
        pass
    return 'miss', None, None


async def downstatus(client, statusfile, message, chat):
    while not os.path.exists(statusfile):
        await asyncio.sleep(3)
    while os.path.exists(statusfile):
        try:
            with open(statusfile, "r", encoding='utf-8') as downread:
                txt = downread.read()
            await client.edit_message_text(chat, message.id, f"{txt}")
            await asyncio.sleep(5)
        except:
            await asyncio.sleep(5)
async def upstatus(client, statusfile, message, chat):
    while not os.path.exists(statusfile):
        await asyncio.sleep(3)
    while os.path.exists(statusfile):
        try:
            with open(statusfile, "r", encoding='utf-8') as upread:
                txt = upread.read()
            await client.edit_message_text(chat, message.id, f"{txt}")
            await asyncio.sleep(5)
        except:
            await asyncio.sleep(5)
def progress(current, total, message, type):
    if batch_temp.IS_BATCH.get(message.from_user.id):
        raise Exception("Cancelled")
    if not hasattr(progress, "cache"):
        progress.cache = {}
   
    now = time.time()
    task_id = f"{message.id}{type}"
    last_time = progress.cache.get(task_id, 0)
   
    if not hasattr(progress, "start_time"):
        progress.start_time = {}
    if task_id not in progress.start_time:
        progress.start_time[task_id] = now
       
    if (now - last_time) > 5 or current == total:
        try:
            percentage = current * 100 / total
            speed = current / (now - progress.start_time[task_id]) if (now - progress.start_time[task_id]) > 0 else 0
            eta = (total - current) / speed if speed > 0 else 0
            elapsed = now - progress.start_time[task_id]
           
            filled_length = int(percentage / 5)
            bar = '█' * filled_length + ' ' * (20 - filled_length)
           
            status = script.PROGRESS_BAR.format(
                bar=bar,
                percentage=percentage,
                current=humanbytes(current),
                total=humanbytes(total),
                speed=humanbytes(speed),
                elapsed=TimeFormatter(elapsed * 1000),
                eta=TimeFormatter(eta * 1000)
            )
           
            with open(f'{message.id}{type}status.txt', "w", encoding='utf-8') as fileup:
                fileup.write(status)
               
            progress.cache[task_id] = now
           
            if current == total:
                progress.start_time.pop(task_id, None)
                progress.cache.pop(task_id, None)
        except:
            pass
@Client.on_message(filters.command(["start"]))
async def send_start(client: Client, message: Message):
    if not await db.is_user_exist(message.from_user.id):
        await db.add_user(message.from_user.id, message.from_user.first_name)
    try:
        await message.react(emoji=random.choice(REACTIONS), big=True)
    except:
        pass
    apis = ["https://api.waifu.pics/sfw/waifu", "https://nekos.life/api/v2/img/waifu"]
    api_url = random.choice(apis)
    try:
        response = requests.get(api_url)
        response.raise_for_status()
        photo_url = response.json()["url"]
    except Exception as e:
        logger.error(f"Failed to fetch image from API: {e}")
        photo_url = "https://i.postimg.cc/kX9tjGXP/16.png"
    buttons = [
        [
            InlineKeyboardButton("💎 Buy Premium", callback_data="buy_premium"),
            InlineKeyboardButton("🆘 Help & Guide", callback_data="help_btn")
        ],
        [
            InlineKeyboardButton("⚙️ Settings Panel", callback_data="settings_btn"),
            InlineKeyboardButton("ℹ️ About Bot", callback_data="about_btn")
        ],
        [
            InlineKeyboardButton('📢 Channels', callback_data="channels_info"),
            InlineKeyboardButton('👨‍💻 Developers', callback_data="dev_info")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(buttons)
    bot = await client.get_me()
    await client.send_photo(
        chat_id=message.chat.id,
        photo=photo_url,
        caption=script.START_TXT.format(message.from_user.mention, bot.username, bot.first_name),
        reply_markup=reply_markup,
        reply_to_message_id=message.id,
        parse_mode=enums.ParseMode.HTML
    )
@Client.on_message(filters.command(["help"]))
async def send_help(client: Client, message: Message):
    buttons = [[InlineKeyboardButton("❌ Close Menu", callback_data="close_btn")]]
    await client.send_message(
        chat_id=message.chat.id,
        text=script.HELP_TXT,
        reply_markup=InlineKeyboardMarkup(buttons),
        parse_mode=enums.ParseMode.HTML
    )
@Client.on_message(filters.command(["plan", "myplan", "premium"]))
async def send_plan(client: Client, message: Message):
    buttons = [
        [InlineKeyboardButton("📸 Send Payment Proof", url="https://t.me/DmOwner")],
        [InlineKeyboardButton("❌ Close Menu", callback_data="close_btn")]
    ]
    await client.send_photo(
        chat_id=message.chat.id,
        photo=SUBSCRIPTION,
        caption=script.PREMIUM_TEXT.format(UPI_ID, QR_CODE),
        reply_markup=InlineKeyboardMarkup(buttons),
        parse_mode=enums.ParseMode.HTML
    )
@Client.on_message(filters.command(["cancel"]))
async def send_cancel(client: Client, message: Message):
    batch_temp.IS_BATCH[message.from_user.id] = True
    await message.reply_text("❌ Batch Process Cancelled Successfully.")
async def settings_panel(client, callback_query):
    """
    Renders the Settings Menu with professional layout.
    """
    user_id = callback_query.from_user.id
    is_premium = await db.check_premium(user_id)
    badge = "💎 Premium Member" if is_premium else "👤 Standard User"
   
    buttons = InlineKeyboardMarkup([
        [InlineKeyboardButton("📜 Command List", callback_data="cmd_list_btn")],
        [InlineKeyboardButton("📊 Usage Stats", callback_data="user_stats_btn")],
        [InlineKeyboardButton("🗑 Dump Chat Settings", callback_data="dump_chat_btn")],
        [InlineKeyboardButton("🖼 Manage Thumbnail", callback_data="thumb_btn")],
        [InlineKeyboardButton("📝 Edit Caption", callback_data="caption_btn")],
        [InlineKeyboardButton("⬅️ Return to Home", callback_data="start_btn")]
    ])
   
    text = f"<b>⚙️ Settings Dashboard</b>\n\n<b>Account Status:</b> {badge}\n<b>User ID:</b> <code>{user_id}</code>\n\n<i>Customize and manage your bot preferences below for an optimized experience:</i>"
   
    await callback_query.edit_message_caption(
        caption=text,
        reply_markup=buttons,
        parse_mode=enums.ParseMode.HTML
    )
@Client.on_message(filters.text & filters.private & ~filters.regex("^/"))
async def save(client: Client, message: Message):
    if "https://t.me/" in message.text:
       
        is_limit_reached = await db.check_limit(message.from_user.id)
        if is_limit_reached:
            btn = InlineKeyboardMarkup([[InlineKeyboardButton("💎 Upgrade to Premium", callback_data="buy_premium")]])
            return await message.reply_photo(
                photo=SUBSCRIPTION,
                caption=script.LIMIT_REACHED,
                reply_markup=btn,
                parse_mode=enums.ParseMode.HTML
            )
       
        if batch_temp.IS_BATCH.get(message.from_user.id) == False:
            return await message.reply_text("<b>⚠️ A Task is Currently Processing.</b>\n<i>Please wait for completion or use /cancel to stop.</i>", parse_mode=enums.ParseMode.HTML)
        datas = message.text.split("/")
        temp = datas[-1].replace("?single", "").split("-")
        fromID = int(temp[0].strip())
        try:
            toID = int(temp[1].strip())
        except:
            toID = fromID
        batch_temp.IS_BATCH[message.from_user.id] = False
        is_private_link = "https://t.me/c/" in message.text
        is_batch = "https://t.me/b/" in message.text
        is_public_link = not is_private_link and not is_batch
        # Source identity for cache: channel ID + message ID is the only
        # ID known before login. Public usernames are resolved to the
        # numeric channel ID so t.me/name/123 and t.me/c/.../123 share
        # one cache record.
        if is_private_link:
            source_chat = int("-100" + datas[4])
        elif is_batch:
            source_chat = datas[4]
        else:
            source_chat = datas[3]
            try:
                source_chat = (await client.get_chat(source_chat)).id
            except Exception:
                pass
        for msgid in range(fromID, toID + 1):
           
            if batch_temp.IS_BATCH.get(message.from_user.id):
                break
           
            source_key = cache_key(source_chat, msgid)
            cache_status, _, cache_record = await try_send_from_cache(
                client, message, source_key
            )
            if cache_status == 'hit':
                if (cache_record or {}).get('file_type') != "Text":
                    await db.add_traffic(message.from_user.id)
                await asyncio.sleep(1)
                continue
            if cache_status == 'blocked':
                await asyncio.sleep(1)
                continue
            if is_public_link:
                username = datas[3]
                try:
                    sent_message = await client.copy_message(
                        chat_id=message.chat.id,
                        from_chat_id=username,
                        message_id=msgid,
                        reply_to_message_id=message.id
                    )
                    dump_copies = await dump_saved_content(client, message.from_user.id, sent_message)
                    await save_to_cache(source_key, dump_copies, sent_message)
                    await db.add_traffic(message.from_user.id)
                    await asyncio.sleep(1)
                    continue
                except Exception as e:
                    pass
            user_data = await db.get_session(message.from_user.id)
            if user_data is None:
                await message.reply(
                    "<b>🔒 Authentication Required</b>\n\n"
                    "<i>Access to this content requires login.</i>\n"
                    "<i>Use /login to securely authorize your account.</i>",
                    parse_mode=enums.ParseMode.HTML
                )
                batch_temp.IS_BATCH[message.from_user.id] = True
                return
            try:
                acc = Client(
                    "saverestricted",
                    session_string=user_data,
                    api_hash=API_HASH,
                    api_id=API_ID,
                    in_memory=True,
                    max_concurrent_transmissions=10
                )
                await acc.connect()
            except Exception as e:
                batch_temp.IS_BATCH[message.from_user.id] = True
                return await message.reply(f"<b>❌ Authentication Failed</b>\n\n<i>Your session may have expired. Please /logout and /login again.</i>\n<code>{e}</code>", parse_mode=enums.ParseMode.HTML)
            if is_private_link:
                chatid = int("-100" + datas[4])
                await handle_restricted_content(client, acc, message, chatid, msgid, source_key)
            elif is_batch:
                username = datas[4]
                await handle_restricted_content(client, acc, message, username, msgid, source_key)
            else:
                username = datas[3]
                await handle_restricted_content(client, acc, message, username, msgid, source_key)
            await asyncio.sleep(2)
        batch_temp.IS_BATCH[message.from_user.id] = True
async def handle_restricted_content(client: Client, acc, message: Message, chat_target, msgid, source_key=None):
    try:
        msg: Message = await acc.get_messages(chat_target, msgid)
    except Exception as e:
        logger.error(f"Error fetching message: {e}")
        return
    if msg.empty:
        return
   
    msg_type = get_message_type(msg)
    if not msg_type:
        return
    file_size = 0
    if msg_type == "Document": file_size = msg.document.file_size
    elif msg_type == "Video": file_size = msg.video.file_size
    elif msg_type == "Audio": file_size = msg.audio.file_size
   
    if file_size > FREE_LIMIT_SIZE:
        if not await db.check_premium(message.from_user.id):
            btn = InlineKeyboardMarkup([[InlineKeyboardButton("💎 Upgrade to Premium", callback_data="buy_premium")]])
            await client.send_message(
                message.chat.id,
                script.SIZE_LIMIT,
                reply_markup=btn,
                parse_mode=enums.ParseMode.HTML
            )
            return
    # Same file already cached from another channel? file_unique_id is
    # only known now that the message is fetched, but matching it here
    # still saves the download + upload.
    _, file_unique_id, _, _ = media_info(msg)
    if file_unique_id and source_key:
        try:
            cached = await db.get_cache_by_unique(file_unique_id)
        except Exception:
            cached = None
        if cached and cached.get('source_key') != source_key:
            cache_status, _, _ = await try_send_from_cache(
                client, message, source_key, record=cached
            )
            if cache_status in ('hit', 'blocked'):
                if cache_status == 'hit':
                    # This link now points at the same dump copies too.
                    await save_to_cache(
                        source_key, cached.get('dump_copies') or [], None,
                        source_msg=msg,
                    )
                    if msg_type != "Text":
                        await db.add_traffic(message.from_user.id)
                return
    if msg_type == "Text":
        try:
            sent_message = await client.send_message(message.chat.id, msg.text, entities=msg.entities, parse_mode=enums.ParseMode.HTML)
            dump_copies = await dump_saved_content(client, message.from_user.id, sent_message)
            await save_to_cache(source_key, dump_copies, sent_message, source_msg=msg)
            return
        except:
            return
    await db.add_traffic(message.from_user.id)
    smsg = await client.send_message(message.chat.id, '<b>⬇️ Starting Download...</b>', reply_to_message_id=message.id, parse_mode=enums.ParseMode.HTML)
   
    temp_dir = f"downloads/{message.id}"
    if not os.path.exists(temp_dir): os.makedirs(temp_dir)
    try:
        asyncio.create_task(downstatus(client, f'{message.id}downstatus.txt', smsg, message.chat.id))
       
        file = await acc.download_media(
            msg,
            file_name=f"{temp_dir}/",
            progress=progress,
            progress_args=[message, "down"]
        )
       
        if os.path.exists(f'{message.id}downstatus.txt'): os.remove(f'{message.id}downstatus.txt')
    except Exception as e:
        if batch_temp.IS_BATCH.get(message.from_user.id) or "Cancelled" in str(e):
            if os.path.exists(temp_dir): shutil.rmtree(temp_dir)
            return await smsg.edit("❌ **Task Cancelled**")
        return await smsg.delete()
    try:
        asyncio.create_task(upstatus(client, f'{message.id}upstatus.txt', smsg, message.chat.id))
       
        ph_path = None
        thumb_id = await db.get_thumbnail(message.from_user.id)
       
        if thumb_id:
            try:
                ph_path = await client.download_media(thumb_id, file_name=f"{temp_dir}/custom_thumb.jpg")
            except Exception as e:
                logger.error(f"Failed to download custom thumb: {e}")
        if not ph_path:
            try:
                if msg_type == "Video" and msg.video.thumbs:
                    ph_path = await acc.download_media(msg.video.thumbs[0].file_id, file_name=f"{temp_dir}/thumb.jpg")
                elif msg_type == "Document" and msg.document.thumbs:
                    ph_path = await acc.download_media(msg.document.thumbs[0].file_id, file_name=f"{temp_dir}/thumb.jpg")
            except:
                pass
        custom_caption = await db.get_caption(message.from_user.id)
        if custom_caption:
            final_caption = custom_caption.format(filename=file.split("/")[-1], size=humanbytes(file_size))
        else:
            final_caption = script.CAPTION.format(file_name=file.split("/")[-1])
            if msg.caption:
                final_caption += f"\n\n{msg.caption}"
        sent_message = None
        if msg_type == "Document":
            sent_message = await client.send_document(message.chat.id, file, thumb=ph_path, caption=final_caption, progress=progress, progress_args=[message, "up"])
        elif msg_type == "Video":
            sent_message = await client.send_video(message.chat.id, file, duration=msg.video.duration, width=msg.video.width, height=msg.video.height, thumb=ph_path, caption=final_caption, progress=progress, progress_args=[message, "up"])
        elif msg_type == "Audio":
            sent_message = await client.send_audio(message.chat.id, file, thumb=ph_path, caption=final_caption, progress=progress, progress_args=[message, "up"])
        elif msg_type == "Photo":
            sent_message = await client.send_photo(message.chat.id, file, caption=final_caption)
        # Copy exactly what the user received into the dump channel(s).
        # Server-side copy: no second download/upload of the file.
        # Then cache it: the next request for this link is served from
        # the dump copy with no login, download or upload.
        dump_copies = await dump_saved_content(client, message.from_user.id, sent_message)
        await save_to_cache(source_key, dump_copies, sent_message, source_msg=msg)

    except Exception as e:
         await smsg.edit(f"Upload Failed: {e}")
    if os.path.exists(f'{message.id}upstatus.txt'): os.remove(f'{message.id}upstatus.txt')
    if os.path.exists(temp_dir): shutil.rmtree(temp_dir)
    await client.delete_messages(message.chat.id, [smsg.id])
@Client.on_callback_query()
async def button_callbacks(client: Client, callback_query: CallbackQuery):
    data = callback_query.data
    message = callback_query.message
    if not message: return
   # --- DEVELOPER INFO ---
    if data == "dev_info":
        await callback_query.answer(
            text=dev_text,
            show_alert=True
        )
    elif data == "channels_info":
        await callback_query.answer(
            text=channels_text,
            show_alert=True
        )
    elif data == "settings_btn":
        await settings_panel(client, callback_query)
    elif data == "buy_premium":
        buttons = [
            [InlineKeyboardButton("📸 Send Payment Proof", url="https://t.me/DmOwner")],
            [InlineKeyboardButton("⬅️ Back to Home", callback_data="start_btn")]
        ]
        await client.edit_message_media(
            chat_id=message.chat.id,
            message_id=message.id,
            media=InputMediaPhoto(
                media=SUBSCRIPTION,
                caption=script.PREMIUM_TEXT.format(callback_query.from_user.mention, UPI_ID, QR_CODE)
            ),
            reply_markup=InlineKeyboardMarkup(buttons)
        )
    elif data == "help_btn":
        buttons = [[InlineKeyboardButton("⬅️ Back to Home", callback_data="start_btn")]]
        await client.edit_message_caption(
            chat_id=message.chat.id,
            message_id=message.id,
            caption=script.HELP_TXT,
            reply_markup=InlineKeyboardMarkup(buttons),
            parse_mode=enums.ParseMode.HTML
        )
  
    elif data == "about_btn":
        buttons = [[InlineKeyboardButton("⬅️ Back to Home", callback_data="start_btn")]]
        await client.edit_message_caption(
            chat_id=message.chat.id,
            message_id=message.id,
            caption=script.ABOUT_TXT,
            reply_markup=InlineKeyboardMarkup(buttons),
            parse_mode=enums.ParseMode.HTML
        )
    elif data == "start_btn":
        bot = await client.get_me()
        apis = ["https://api.waifu.pics/sfw/waifu", "https://nekos.life/api/v2/img/waifu"]
        api_url = random.choice(apis)
        try:
            response = requests.get(api_url)
            response.raise_for_status()
            photo_url = response.json()["url"]
        except Exception as e:
            logger.error(f"Failed to fetch image from API: {e}")
            photo_url = "https://i.postimg.cc/cC7txyhz/15.png"
        buttons = [
            [
                InlineKeyboardButton("💎 Buy Premium", callback_data="buy_premium"),
                InlineKeyboardButton("🆘 Help & Guide", callback_data="help_btn")
            ],
            [
                InlineKeyboardButton("⚙️ Settings Panel", callback_data="settings_btn"),
                InlineKeyboardButton("ℹ️ About Bot", callback_data="about_btn")
            ],
            [
                InlineKeyboardButton('📢 Channels', callback_data="channels_info"),
                InlineKeyboardButton('👨‍💻 Developers', callback_data="dev_info")
            ]
        ]
        await client.edit_message_media(
            chat_id=message.chat.id,
            message_id=message.id,
            media=InputMediaPhoto(
                media=photo_url,
                caption=script.START_TXT.format(callback_query.from_user.mention, bot.username, bot.first_name)
            ),
            reply_markup=InlineKeyboardMarkup(buttons)
        )
    elif data == "close_btn":
        await message.delete()
    elif data in ["cmd_list_btn", "user_stats_btn", "dump_chat_btn", "thumb_btn", "caption_btn"]:
        pass
    await callback_query.answer()
