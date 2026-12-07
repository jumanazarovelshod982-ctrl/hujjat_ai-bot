import aiosqlite
from datetime import date
DB_PATH = "hujjat_ai.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            full_name TEXT,
            joined_at TEXT DEFAULT CURRENT_TIMESTAMP,
            premium_until TEXT
        )""")
        await db.execute("""
        CREATE TABLE IF NOT EXISTS usage (
            user_id INTEGER,
            day TEXT,
            count INTEGER DEFAULT 0,
            PRIMARY KEY(user_id, day)
        )""")
        await db.commit()

async def register_user(user_id, full_name):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT OR IGNORE INTO users(user_id, full_name) VALUES(?, ?)", (user_id, full_name))
        await db.execute("UPDATE users SET full_name=? WHERE user_id=?", (full_name, user_id))
        await db.commit()

async def is_premium(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT premium_until FROM users WHERE user_id=?", (user_id,))
        row = await cur.fetchone()
    if not row or not row[0]:
        return False
    return row[0] >= date.today().isoformat()

async def use_quota(user_id, limit):
    if await is_premium(user_id):
        return True, 0
    today = date.today().isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT count FROM usage WHERE user_id=? AND day=?", (user_id, today))
        row = await cur.fetchone()
        count = row[0] if row else 0
        if count >= limit:
            return False, 0
        await db.execute("""
        INSERT INTO usage(user_id, day, count) VALUES(?, ?, 1)
        ON CONFLICT(user_id, day) DO UPDATE SET count=count+1
        """, (user_id, today))
        await db.commit()
        return True, limit - count - 1

async def stats():
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT COUNT(*) FROM users")
        users = (await cur.fetchone())[0]
        cur = await db.execute("SELECT COUNT(*) FROM users WHERE premium_until >= date('now')")
        premium = (await cur.fetchone())[0]
    return users, premium

async def grant_premium(user_id, days):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
        INSERT OR IGNORE INTO users(user_id, full_name) VALUES(?, ?)
        """, (user_id, "Telegram user"))
        await db.execute("""
        UPDATE users SET premium_until=date(
            CASE WHEN premium_until > date('now') THEN premium_until ELSE date('now') END,
            '+' || ? || ' days'
        ) WHERE user_id=?
        """, (days, user_id))
        await db.commit()
