import aiosqlite
import asyncio
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

DB_PATH = "sentinel.db"

async def init_db():
    """Initializes the database schema if it doesn't exist."""
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute('''
                CREATE TABLE IF NOT EXISTS assets (
                    domain TEXT PRIMARY KEY,
                    is_live BOOLEAN,
                    first_seen TIMESTAMP,
                    last_seen TIMESTAMP
                )
            ''')
            await db.execute('''
                CREATE TABLE IF NOT EXISTS vulnerabilities (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    domain TEXT,
                    vuln_type TEXT,
                    severity TEXT,
                    details TEXT,
                    discovered_at TIMESTAMP,
                    notified BOOLEAN DEFAULT 0,
                    UNIQUE(domain, vuln_type)
                )
            ''')
            await db.commit()
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise

async def record_asset(domain: str, is_live: bool):
    """Records an asset or updates its last_seen timestamp."""
    try:
        now = datetime.utcnow()
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute('''
                INSERT INTO assets (domain, is_live, first_seen, last_seen)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(domain) DO UPDATE SET 
                    is_live=excluded.is_live,
                    last_seen=excluded.last_seen
            ''', (domain, is_live, now, now))
            await db.commit()
    except Exception as e:
        logger.error(f"Failed to record asset {domain}: {e}")

async def record_vulnerability(domain: str, vuln_type: str, severity: str, details: str) -> bool:
    """
    Records a vulnerability. Returns True if it's new (needs notification), 
    False if we already knew about it.
    """
    try:
        now = datetime.utcnow()
        async with aiosqlite.connect(DB_PATH) as db:
            cursor = await db.execute('''
                INSERT INTO vulnerabilities (domain, vuln_type, severity, details, discovered_at, notified)
                VALUES (?, ?, ?, ?, ?, 0)
                ON CONFLICT(domain, vuln_type) DO NOTHING
            ''', (domain, vuln_type, severity, details, now))
            await db.commit()
            return cursor.rowcount > 0
    except Exception as e:
        logger.error(f"Failed to record vulnerability for {domain}: {e}")
        # Fail closed: if we can't record it, better to assume it's not new rather than spam alerts,
        # or maybe we should return True so we don't miss it? Fail closed for notifications = don't spam.
        return False

async def mark_notified(vuln_id: int):
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute('UPDATE vulnerabilities SET notified=1 WHERE id=?', (vuln_id,))
            await db.commit()
    except Exception as e:
        logger.error(f"Failed to mark vuln {vuln_id} as notified: {e}")
