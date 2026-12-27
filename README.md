# 🚀 Save Restricted Content Bot (Advanced)

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue?logo=python&style=for-the-badge">
  <img src="https://img.shields.io/badge/Library-Pyrogram-yellow?logo=telegram&style=for-the-badge">
  <img src="https://img.shields.io/badge/Database-MongoDB-green?logo=mongodb&style=for-the-badge">
  <img src="https://img.shields.io/badge/Status-Stable-success?style=for-the-badge">
</p>

<p align="center">
<b>A cleaner and improved version of the Save Restricted Content Bot with a better structure, smoother workflow, and practical features for real usage.</b>
</p>

<p align="center">
  <a href="https://github.com/abhinai2244/SAVE-RESTRICT-BOT">
    <img src="https://img.shields.io/badge/View-Original%20Repository-black?style=for-the-badge&logo=github">
  </a>
</p>

---

## 🔗 Quick Links

<p align="center">
  <a href="#-features"><img src="https://img.shields.io/badge/Features-View-blue?style=for-the-badge"></a>
  <a href="#-deployment"><img src="https://img.shields.io/badge/Deployment-Setup-green?style=for-the-badge"></a>
  <a href="#-commands"><img src="https://img.shields.io/badge/Commands-List-orange?style=for-the-badge"></a>
  <a href="#-support"><img src="https://img.shields.io/badge/Support-Telegram-blue?style=for-the-badge&logo=telegram"></a>
</p>

---

# 🚀 Features

<details open>
<summary><b>📦 Core Features</b></summary>

- **Save Restricted Content** — Download text, media, and files from restricted channels.
- **Batch Mode** — Bulk download messages from public or private channels with auto-detection.
- **User Login** — Login using `/login` to enable downloading capabilities.

### ⚙️ Customization

- Dump channel — saved content is also copied to the owner dump channel(s) (`DUMP_CHANNEL`, comma-separated for several) and/or the user's own dump chat (`/setchat`)
- Feedback / live support — users send a normal message, it is forwarded to the admin chat, and the admin replies by replying to the forwarded message (`/feedback on|off|set <chat_id>|status`, `/livegram_autodelete <seconds|off>`, `/livegram_rstrmsg on|off`). Save links, commands and `/login` steps (phone/OTP/password) are never forwarded. Default destination is the owner; no extra setting needed
- Cache — repeat requests for the same link are served instantly from the dump channel copy (no login, download or upload). Needs `DUMP_CHANNEL` set; no extra setting. If a dump copy is deleted, the bot falls back to the normal route and re-caches it
- Set custom captions (`/set_caption`)
- Set custom thumbnails (`/set_thumb`)
- Auto-delete or replace specific words

### 💎 Premium System

- Built-in system for free and premium users
- Admin-controlled premium access

### 👑 Admin Tools

- Broadcast messages
- Ban / Unban users
- Add/remove admins through the bot (`/addadmin`, `/deladmin`, `/admins` — owner only, stored in MongoDB; added admins get every admin command)
- Manage premium status

### 🧠 Persistent Storage

- MongoDB-based user data and settings

### ☁️ Keep Alive

- Supports uptime services for Render / Heroku deployments

</details>

---

# 🛠 Deployment

## ✅ Prerequisites

- Python **3.10+**
- MongoDB Database
- Telegram API ID & Hash
- Bot Token

---

## ⚙️ Environment Variables

<details>
<summary><b>Click to Expand</b></summary>

| Variable        | Description                                |
| --------------- | ------------------------------------------ |
| `BOT_TOKEN`     | Telegram Bot Token from BotFather          |
| `API_ID`        | Telegram API ID                            |
| `API_HASH`      | Telegram API Hash                          |
| `ADMINS`        | Comma-separated Admin User IDs             |
| `OWNER_ID`      | Optional. Only this user can `/addadmin` / `/deladmin`. If unset, the first ID in `ADMINS` is the owner |
| `DB_URI`        | MongoDB Connection String                  |
| `DB_NAME`       | Database Name (default: `SaveRestricted2`) |
| `LOG_CHANNEL`   | Channel ID for logging users and errors    |
| `DUMP_CHANNEL`  | Owner dump channel ID(s), comma-separated (e.g. `-100111,-100222`) — every file/text the bot sends a user is also copied there (bot must be admin there), and repeat links are served from this copy via cache |
| `ERROR_MESSAGE` | Send error messages to users               |
| `KEEP_ALIVE`    | Use an uptime service like UptimeRobot     |

</details>

---

## 💻 Local Setup

<details open>
<summary><b>Installation Steps</b></summary>

### Clone the repository

```bash
git clone https://github.com/abhinai2244/SAVE-RESTRICT-BOT.git
cd save-restricted-content-bot
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the bot

```bash
python bot.py
```

</details>

---

## 🐳 Docker

```bash
docker build -t save-restricted-bot .
docker run -d --env-file .env save-restricted-bot
```

---

# 📝 Commands

## 👤 User Commands

<details>
<summary><b>Click to Expand</b></summary>

| Command     | Action                   |
| ----------- | ------------------------ |
| `/start`    | Start the bot            |
| `/help`     | Get help information     |
| `/login`    | Login to your account    |
| `/logout`   | Logout from your account |
| `/cancel`   | Cancel batch process     |
| `/settings` | Open settings menu       |
| `/myplan`   | Check your current plan  |
| `/premium`  | View premium details     |

### ⚙️ Customization

- `/set_caption`
- `/see_caption`
- `/del_caption`
- `/set_thumb`
- `/view_thumb`
- `/del_thumb`
- `/thumb_mode`
- `/set_del_word`
- `/rem_del_word`
- `/set_repl_word`
- `/rem_repl_word`
- `/setchat`

</details>

---

## 👑 Admin Commands

<details>
<summary><b>Click to Expand</b></summary>

- `/broadcast`
- `/ban` / `/unban`
- `/add_premium` / `/remove_premium`
- `/users`
- `/premium_users`
- `/set_dump`
- `/dblink` (owner only)
- `/addadmin` / `/deladmin` / `/admins` (owner only)
- `/feedback` / `/livegram_autodelete` / `/livegram_rstrmsg`

</details>

---

# 🤝 Contributors

<p align="center">
  <a href="https://t.me/cantarella_wuwa">
    <img src="https://img.shields.io/badge/Abhi-Telegram-blue?style=for-the-badge&logo=telegram">
  </a>
  &nbsp;
  <a href="https://github.com/LastPerson07/">
    <img src="https://img.shields.io/badge/LastPerson07-GitHub-black?style=for-the-badge&logo=github">
  </a>
</p>

---

# 📞 Support

<p align="center">
  <a href="https://t.me/cantarellabots">
    <img src="https://img.shields.io/badge/cantarella-Official%20Channel-blue?style=for-the-badge&logo=telegram">
  </a>
  <br><br>
  <a href="https://t.me/THEUPDATEDGUYS">
    <img src="https://img.shields.io/badge/Updates-Channel-blue?style=for-the-badge&logo=telegram">
  </a>
</p>

---

<p align="center">
⭐ If this project helped you, consider starring the repository!
</p>
