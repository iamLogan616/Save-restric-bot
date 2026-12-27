# Admin check shared by every admin command.
#
# A user is an admin when they are the OWNER_ID, are listed in the
# ADMINS env variable, or were added through the bot with /addadmin
# (stored in MongoDB, so they survive restarts/redeploys).
# Only the owner can add or remove bot admins.

from pyrogram import filters

from config import ADMINS, OWNER_ID
from database.db import db


def is_owner(user_id) -> bool:
    return bool(OWNER_ID) and int(user_id) == int(OWNER_ID)


def is_env_admin(user_id) -> bool:
    return int(user_id) in ADMINS


async def is_admin_user(user_id) -> bool:
    if not user_id:
        return False
    if is_owner(user_id) or is_env_admin(user_id):
        return True
    return await db.is_db_admin(user_id)


async def _admin_filter(_, __, message):
    user = getattr(message, "from_user", None)
    return bool(user) and await is_admin_user(user.id)


async def _owner_filter(_, __, message):
    user = getattr(message, "from_user", None)
    return bool(user) and is_owner(user.id)


# Use these instead of filters.user(ADMINS) so /addadmin admins get
# every admin command, not only the feedback system.
admin_filter = filters.create(_admin_filter)
owner_filter = filters.create(_owner_filter)
