import aiosqlite
import json
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "../bizai.db")

async def get_db():
    db = await aiosqlite.connect(DB_PATH)
    db.row_factory = aiosqlite.Row
    try:
        yield db
    finally:
        await db.close()

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id TEXT PRIMARY KEY,
                name TEXT,
                email TEXT UNIQUE,
                location TEXT,
                communication_style TEXT DEFAULT 'neutral',
                preferences TEXT DEFAULT '[]',
                churn_risk_score REAL DEFAULT 0.0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS interactions (
                id TEXT PRIMARY KEY,
                customer_id TEXT NOT NULL,
                bot_mode TEXT NOT NULL,
                summary TEXT,
                sentiment TEXT DEFAULT 'neutral',
                outcome TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES customers(id)
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,
                customer_id TEXT NOT NULL,
                bot_mode TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                sentiment_score REAL DEFAULT 0.0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES customers(id)
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id TEXT PRIMARY KEY,
                customer_id TEXT NOT NULL,
                product_id TEXT NOT NULL,
                product_title TEXT NOT NULL,
                product_price REAL NOT NULL,
                quantity INTEGER DEFAULT 1,
                delivery_address TEXT,
                city TEXT,
                pincode TEXT,
                payment_method TEXT DEFAULT 'COD',
                status TEXT DEFAULT 'placed',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES customers(id)
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS escalation_logs (
                id TEXT PRIMARY KEY,
                customer_id TEXT NOT NULL,
                customer_name TEXT,
                issue_summary TEXT,
                sentiment_trajectory TEXT,
                conversation_log TEXT,
                recommended_action TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES customers(id)
            )
        """)

        await db.commit()
        print("✅ Database initialized successfully")