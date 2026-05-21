import json
import uuid
from datetime import datetime
from typing import Optional
import aiosqlite
from core.database import DB_PATH

async def get_or_create_customer(name: str, email: str) -> dict:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM customers WHERE email = ?", (email,)
        ) as cursor:
            row = await cursor.fetchone()
        if row:
            return dict(row)
        customer_id = str(uuid.uuid4())
        await db.execute(
            """INSERT INTO customers (id, name, email, preferences)
               VALUES (?, ?, ?, ?)""",
            (customer_id, name, email, "[]")
        )
        await db.commit()
        return {
            "id": customer_id, "name": name, "email": email,
            "location": None, "communication_style": "neutral",
            "preferences": "[]", "churn_risk_score": 0.0,
        }

async def get_customer_profile(customer_id: str) -> Optional[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM customers WHERE id = ?", (customer_id,)
        ) as cursor:
            customer = await cursor.fetchone()
        if not customer:
            return None
        profile = dict(customer)
        async with db.execute(
            """SELECT * FROM interactions WHERE customer_id = ?
               ORDER BY created_at DESC LIMIT 10""",
            (customer_id,)
        ) as cursor:
            interactions = [dict(r) for r in await cursor.fetchall()]
        async with db.execute(
            """SELECT * FROM orders WHERE customer_id = ?
               ORDER BY created_at DESC LIMIT 5""",
            (customer_id,)
        ) as cursor:
            orders = [dict(r) for r in await cursor.fetchall()]
        async with db.execute(
            """SELECT sentiment_score FROM messages WHERE customer_id = ?
               ORDER BY created_at DESC LIMIT 5""",
            (customer_id,)
        ) as cursor:
            sentiment_scores = [r[0] for r in await cursor.fetchall()]
        profile["interactions"] = interactions
        profile["orders"] = orders
        profile["recent_sentiment_scores"] = sentiment_scores
        profile["preferences"] = json.loads(profile.get("preferences") or "[]")
        return profile

async def build_memory_context(customer_id: str) -> str:
    profile = await get_customer_profile(customer_id)
    if not profile:
        return "This is a new customer with no prior history."
    orders_text = ""
    if profile["orders"]:
        orders_text = "Recent purchases:\n" + "\n".join([
            f"  - {o['product_title']} (₹{o['product_price']}) | Status: {o['status']}"
            for o in profile["orders"]
        ])
    interactions_text = ""
    if profile["interactions"]:
        interactions_text = "Past interactions:\n" + "\n".join([
            f"  - [{i['bot_mode'].upper()}] {i['summary']} | Outcome: {i['outcome']}"
            for i in profile["interactions"][:5]
        ])
    prefs = ", ".join(profile["preferences"]) if profile["preferences"] else "none recorded"
    churn = profile["churn_risk_score"]
    style = profile["communication_style"]
    return f"""
CUSTOMER MEMORY PROFILE:
Name: {profile['name']}
Location: {profile.get('location') or 'not provided'}
Communication style: {style}
Product preferences: {prefs}
Churn risk score: {churn:.2f} (0=loyal, 1=likely to churn)

{orders_text}

{interactions_text}
""".strip()

async def save_interaction_summary(
    customer_id: str, bot_mode: str, summary: str,
    sentiment: str, outcome: str
):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO interactions (id, customer_id, bot_mode, summary, sentiment, outcome)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (str(uuid.uuid4()), customer_id, bot_mode, summary, sentiment, outcome)
        )
        await db.commit()

async def update_customer_churn_risk(customer_id: str, score: float):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE customers SET churn_risk_score = ?, updated_at = ? WHERE id = ?",
            (score, datetime.utcnow().isoformat(), customer_id)
        )
        await db.commit()

async def update_customer_location(customer_id: str, location: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE customers SET location = ?, updated_at = ? WHERE id = ?",
            (location, datetime.utcnow().isoformat(), customer_id)
        )
        await db.commit()

async def save_message(
    customer_id: str, bot_mode: str, role: str,
    content: str, sentiment_score: float = 0.0
):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO messages (id, customer_id, bot_mode, role, content, sentiment_score)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (str(uuid.uuid4()), customer_id, bot_mode, role, content, sentiment_score)
        )
        await db.commit()

async def get_conversation_history(customer_id: str, bot_mode: str, limit: int = 20) -> list:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT role, content FROM messages
               WHERE customer_id = ? AND bot_mode = ?
               ORDER BY created_at DESC LIMIT ?""",
            (customer_id, bot_mode, limit)
        ) as cursor:
            rows = await cursor.fetchall()
        return [{"role": r["role"], "content": r["content"]} for r in reversed(rows)]