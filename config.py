"""
Save Restricted Content Bot Configuration

Developed by: LastPerson07Xcantarella
Telegram: @cantarellabots X @THEUPDATEDGUYS

Please retain this credit if you use or modify this project.
"""

import os


# ==============================
# Telegram Bot Credentials
# ==============================

BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
API_ID = int(os.environ.get("API_ID", "0"))
API_HASH = os.environ.get("API_HASH", "")


# ==============================
# Admin Configuration
# ==============================

# Add admin user IDs separated by commas in environment variables
ADMINS = [
    int(admin)
    for admin in os.environ.get("ADMINS", "").replace(" ", ",").split(",")
    if admin.strip()
]

# Owner: the only user who can /addadmin and /deladmin (admins added
# through the bot are stored in MongoDB and survive restarts).
# Optional - if OWNER_ID is not set, the first ID in ADMINS is the owner,
# so no new env variable is needed for the existing setup.
OWNER_ID = int(os.environ.get("OWNER_ID", "0") or 0) or (ADMINS[0] if ADMINS else 0)
if OWNER_ID and OWNER_ID not in ADMINS:
    ADMINS.append(OWNER_ID)


# ==============================
# Database Configuration
# ==============================

DB_URI = os.environ.get("DB_URI", "")
DB_NAME = os.environ.get("DB_NAME", "SaveRestricted2")


# ==============================
# Logging Configuration
# ==============================

# Replace with your Telegram log channel ID (example: -1001234567890)
LOG_CHANNEL = int(os.environ.get("LOG_CHANNEL", "0"))


# ==============================
# Dump Channel Configuration
# ==============================

# Owner dump channel(s): every file/text the bot successfully sends to a
# user is also copied to each of these chats. The bot must be an admin
# (with post permission) in each dump channel.
# One channel:      DUMP_CHANNEL=-1001234567890
# Several channels: DUMP_CHANNEL=-1001234567890,-1009876543210
# Leave it unset to disable the owner dump. This is separate from a
# user's own dump chat set with /setchat, which keeps working as well.
DUMP_CHANNEL = []
for _part in os.environ.get("DUMP_CHANNEL", "-1005954934946").split(","):
    _part = _part.strip()
    if _part and int(_part) not in DUMP_CHANNEL:
        DUMP_CHANNEL.append(int(_part))


# ==============================
# Error Handling
# ==============================

# Set to True to send error messages to users
ERROR_MESSAGE = os.environ.get("ERROR_MESSAGE", "True").lower() == "true"
