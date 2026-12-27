import motor.motor_asyncio
import datetime
from config import DB_NAME, DB_URI
from logger import LOGGER
logger = LOGGER(__name__)
class Database:
   
    def __init__(self, uri, database_name):
        self._client = motor.motor_asyncio.AsyncIOMotorClient(uri)
        self.db = self._client[database_name]
        self.col = self.db.users
        # Cache: source link (chat_id:message_id) -> dump channel copies.
        self.cache_col = self.db.cache
        self._cache_indexes_ready = False
        # Admins added through the bot (/addadmin) and the feedback
        # (live support) system. Env ADMINS/OWNER_ID stay in config.py.
        self.admins_col = self.db.admins
        self.feedback_map_col = self.db.feedback_map
        self.feedback_settings_col = self.db.feedback_settings
    def new_user(self, id, name):
        return dict(
            id = id,
            name = name,
            session = None,
            daily_usage = 0, # Added: Track saves
            limit_reset_time = None # Added: Track 24h reset time
        )
   
    async def add_user(self, id, name):
        user = self.new_user(id, name)
        await self.col.insert_one(user)
        logger.info(f"New user added to DB: {id} - {name}")
   
    async def is_user_exist(self, id):
        user = await self.col.find_one({'id':int(id)})
        return bool(user)
   
    async def total_users_count(self):
        count = await self.col.count_documents({})
        return count
    async def get_all_users(self):
        return self.col.find({})
    async def delete_user(self, user_id):
        await self.col.delete_many({'id': int(user_id)})
        logger.info(f"User deleted from DB: {user_id}")
    async def set_session(self, id, session):
        await self.col.update_one({'id': int(id)}, {'$set': {'session': session}})
    async def get_session(self, id):
        user = await self.col.find_one({'id': int(id)})
        return user.get('session')
    # Caption Support
    async def set_caption(self, id, caption):
        await self.col.update_one({'id': int(id)}, {'$set': {'caption': caption}})
    async def get_caption(self, id):
        user = await self.col.find_one({'id': int(id)})
        return user.get('caption', None)
    async def del_caption(self, id):
        await self.col.update_one({'id': int(id)}, {'$unset': {'caption': ""}})
    # Thumbnail Support
    async def set_thumbnail(self, id, thumbnail):
        await self.col.update_one({'id': int(id)}, {'$set': {'thumbnail': thumbnail}})
    async def get_thumbnail(self, id):
        user = await self.col.find_one({'id': int(id)})
        return user.get('thumbnail', None)
    async def del_thumbnail(self, id):
        await self.col.update_one({'id': int(id)}, {'$unset': {'thumbnail': ""}})
    # cantarella / Modified by You
    # Don't Remove Credit
    # Telegram Channel @cantarellabots
    # Premium Support
    async def add_premium(self, id, expiry_date):
        # When user buys premium, we also reset their limits just in case
        await self.col.update_one({'id': int(id)}, {
            '$set': {
                'is_premium': True,
                'premium_expiry': expiry_date,
                'daily_usage': 0,
                'limit_reset_time': None
            }
        })
        logger.info(f"User {id} granted premium until {expiry_date}")
    async def remove_premium(self, id):
        await self.col.update_one({'id': int(id)}, {'$set': {'is_premium': False, 'premium_expiry': None}})
        logger.info(f"User {id} removed from premium")
    async def check_premium(self, id):
        user = await self.col.find_one({'id': int(id)})
        if user and user.get('is_premium'):
            return user.get('premium_expiry')
        return None
    async def get_premium_users(self):
        return self.col.find({'is_premium': True})
    # Ban Support
    async def ban_user(self, id):
        await self.col.update_one({'id': int(id)}, {'$set': {'is_banned': True}})
        logger.warning(f"User banned: {id}")
    async def unban_user(self, id):
        await self.col.update_one({'id': int(id)}, {'$set': {'is_banned': False}})
        logger.info(f"User unbanned: {id}")
    async def is_banned(self, id):
        user = await self.col.find_one({'id': int(id)})
        return user.get('is_banned', False)
    # Dump Chat Support
    async def set_dump_chat(self, id, chat_id):
        # chat_id=None clears the dump chat (/setchat clear).
        if chat_id is None:
            await self.col.update_one({'id': int(id)}, {'$unset': {'dump_chat': ""}})
        else:
            await self.col.update_one({'id': int(id)}, {'$set': {'dump_chat': int(chat_id)}})
    async def get_dump_chat(self, id):
        user = await self.col.find_one({'id': int(id)})
        if not user:
            return None
        return user.get('dump_chat', None)
    # Cache Support (dump channel copies, served again without download)
    async def _ensure_cache_indexes(self):
        if self._cache_indexes_ready:
            return
        self._cache_indexes_ready = True
        try:
            await self.cache_col.create_index('source_key', unique=True)
            await self.cache_col.create_index('file_unique_id')
        except Exception as e:
            logger.error(f"Cache: could not create indexes: {e}")
    async def get_cache(self, source_key):
        await self._ensure_cache_indexes()
        return await self.cache_col.find_one({'source_key': source_key})
    async def get_cache_by_unique(self, file_unique_id):
        if not file_unique_id:
            return None
        await self._ensure_cache_indexes()
        return await self.cache_col.find_one({'file_unique_id': file_unique_id})
    async def save_cache(self, source_key, dump_copies, file_unique_id=None,
                         file_type=None, file_size=None, file_name=None,
                         caption=None):
        """Remember where the dump copies of one source message live.

        dump_copies: [{'chat_id': int, 'message_id': int}, ...] - owner
        dump channels only, never a user's own dump chat.
        """
        if not source_key or not dump_copies:
            return
        await self._ensure_cache_indexes()
        existing = await self.cache_col.find_one({'source_key': source_key})
        copies = {}
        if existing:
            for copy in existing.get('dump_copies', []):
                copies[int(copy['chat_id'])] = int(copy['message_id'])
        for copy in dump_copies:
            copies[int(copy['chat_id'])] = int(copy['message_id'])
        doc = {
            'source_key': source_key,
            'dump_copies': [
                {'chat_id': chat_id, 'message_id': message_id}
                for chat_id, message_id in copies.items()
            ],
            'file_unique_id': file_unique_id or (existing or {}).get('file_unique_id'),
            'file_type': file_type or (existing or {}).get('file_type'),
            'file_size': file_size or (existing or {}).get('file_size'),
            'file_name': file_name or (existing or {}).get('file_name'),
            'caption': caption if caption is not None else (existing or {}).get('caption'),
            'updated_at': datetime.datetime.now(),
        }
        await self.cache_col.update_one(
            {'source_key': source_key}, {'$set': doc}, upsert=True
        )
    async def remove_dump_copy(self, chat_id, message_id):
        """Forget one dump copy everywhere (it was deleted from dump)."""
        await self.cache_col.update_many(
            {},
            {'$pull': {'dump_copies': {
                'chat_id': int(chat_id), 'message_id': int(message_id),
            }}},
        )
    async def delete_cache(self, source_key):
        await self.cache_col.delete_one({'source_key': source_key})
    # Bot-added Admin Support (/addadmin, /deladmin, /admins)
    async def is_db_admin(self, id):
        try:
            return bool(await self.admins_col.find_one({'_id': int(id)}))
        except Exception as e:
            logger.error(f"Error checking admin status for {id}: {e}")
            return False
    async def add_db_admin(self, id, added_by=None):
        try:
            await self.admins_col.update_one(
                {'_id': int(id)},
                {'$set': {'_id': int(id), 'added_by': added_by,
                          'added_at': datetime.datetime.now()}},
                upsert=True,
            )
            return True
        except Exception as e:
            logger.error(f"Error adding admin {id}: {e}")
            return False
    async def remove_db_admin(self, id):
        try:
            result = await self.admins_col.delete_one({'_id': int(id)})
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"Error removing admin {id}: {e}")
            return False
    async def list_db_admins(self):
        try:
            docs = await self.admins_col.find().to_list(None)
            return [doc['_id'] for doc in docs]
        except Exception as e:
            logger.error(f"Error listing admins: {e}")
            return []
    # Feedback (live support) Support
    async def get_feedback_settings(self):
        doc = await self.feedback_settings_col.find_one({'_id': 'config'})
        return doc or {}
    async def set_feedback_setting(self, key, value):
        await self.feedback_settings_col.update_one(
            {'_id': 'config'},
            {'$set': {key: value, 'updated_at': datetime.datetime.now()}},
            upsert=True,
        )
    async def save_feedback_map(self, admin_msg_id, admin_chat_id, user_id):
        await self.feedback_map_col.update_one(
            {'admin_msg_id': int(admin_msg_id),
             'admin_chat_id': int(admin_chat_id)},
            {'$set': {
                'admin_msg_id': int(admin_msg_id),
                'admin_chat_id': int(admin_chat_id),
                'user_id': int(user_id),
                'created_at': datetime.datetime.now(),
            }},
            upsert=True,
        )
    async def get_feedback_user(self, admin_msg_id, admin_chat_id):
        doc = await self.feedback_map_col.find_one({
            'admin_msg_id': int(admin_msg_id),
            'admin_chat_id': int(admin_chat_id),
        })
        return doc['user_id'] if doc else None
    # Delete/Replace Words Support
    async def set_delete_words(self, id, words):
        await self.col.update_one({'id': int(id)}, {'$addToSet': {'delete_words': {'$each': words}}})
    async def get_delete_words(self, id):
        user = await self.col.find_one({'id': int(id)})
        return user.get('delete_words', [])
    async def remove_delete_words(self, id, words):
        await self.col.update_one({'id': int(id)}, {'$pull': {'delete_words': {'$in': words}}})
    async def set_replace_words(self, id, repl_dict):
        user = await self.col.find_one({'id': int(id)})
        current_repl = user.get('replace_words', {})
        current_repl.update(repl_dict)
        await self.col.update_one({'id': int(id)}, {'$set': {'replace_words': current_repl}})
    async def get_replace_words(self, id):
        user = await self.col.find_one({'id': int(id)})
        return user.get('replace_words', {})
    async def remove_replace_words(self, id, words):
        user = await self.col.find_one({'id': int(id)})
        current_repl = user.get('replace_words', {})
        for w in words:
            current_repl.pop(w, None)
        await self.col.update_one({'id': int(id)}, {'$set': {'replace_words': current_repl}})
    # --------------------------------------------------------
    # NEW FEATURES: Daily Limits (Free User Restriction)
    # --------------------------------------------------------
    async def check_limit(self, id):
        """
        Checks if a user has hit their daily limit.
        Returns: True if BLOCKED (limit reached), False if ALLOWED.
        """
        user = await self.col.find_one({'id': int(id)})
        if not user:
            return False # Should be added via add_user, but safe fallback
       
        # 1. Premium Check: Always allowed
        if user.get('is_premium'):
            return False
        # 2. Check Time Reset
        now = datetime.datetime.now()
        reset_time = user.get('limit_reset_time')
       
        # If reset time has passed or was never set, reset count to 0
        if reset_time is None or now >= reset_time:
            await self.col.update_one(
                {'id': int(id)},
                {'$set': {'daily_usage': 0, 'limit_reset_time': None}}
            )
            return False # Allowed (count is 0)
        # 3. Check Count
        usage = user.get('daily_usage', 0)
        if usage >= 10:
            return True # Blocked
       
        return False # Allowed
    async def add_traffic(self, id):
        """
        Increments usage count.
        If it's the first save of the cycle, sets the 24h timer.
        """
        user = await self.col.find_one({'id': int(id)})
       
        # If premium, do nothing or track stats if you want (currently strictly for limit logic)
        if user.get('is_premium'):
            return
        now = datetime.datetime.now()
        reset_time = user.get('limit_reset_time')
        # Logic: If timer is not running (None), start it for 24 hours from NOW.
        if reset_time is None:
            new_reset_time = now + datetime.timedelta(hours=24)
            await self.col.update_one(
                {'id': int(id)},
                {'$set': {'daily_usage': 1, 'limit_reset_time': new_reset_time}}
            )
        else:
            # Just increment
            await self.col.update_one(
                {'id': int(id)},
                {'$inc': {'daily_usage': 1}}
            )
db = Database(DB_URI, DB_NAME)
