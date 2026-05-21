import uuid
from datetime import datetime
from typing import Optional
import aiosqlite
from core.database import DB_PATH

async def place_order(
    customer_id: str, product_id: str, product_title: str,
    product_price: float, quantity: int, address: str,
    city: str, pincode: str, payment_method: str = "COD"
) -> dict:
    order_id = f"ORD-{str(uuid.uuid4())[:8].upper()}"
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO orders
               (id, customer_id, product_id, product_title, product_price,
                quantity, delivery_address, city, pincode, payment_method, status)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'placed')""",
            (order_id, customer_id, product_id, product_title, product_price,
             quantity, address, city, pincode, payment_method)
        )
        await db.commit()
    return {
        "order_id": order_id,
        "product_title": product_title,
        "product_price": product_price,
        "quantity": quantity,
        "delivery_address": address,
        "city": city,
        "pincode": pincode,
        "payment_method": payment_method,
        "status": "placed",
        "estimated_delivery": "3-5 business days",
        "placed_at": datetime.utcnow().isoformat(),
    }

async def get_order(order_id: str) -> Optional[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM orders WHERE id = ?", (order_id,)
        ) as cursor:
            row = await cursor.fetchone()
        return dict(row) if row else None

async def get_customer_orders(customer_id: str) -> list:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM orders WHERE customer_id = ? ORDER BY created_at DESC",
            (customer_id,)
        ) as cursor:
            rows = await cursor.fetchall()
        return [dict(r) for r in rows]

async def get_all_orders() -> list:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT o.*, c.name as customer_name, c.email as customer_email
               FROM orders o JOIN customers c ON o.customer_id = c.id
               ORDER BY o.created_at DESC LIMIT 50"""
        ) as cursor:
            rows = await cursor.fetchall()
        return [dict(r) for r in rows]

async def save_escalation_log(
    customer_id: str, customer_name: str, issue_summary: str,
    sentiment_trajectory: str, conversation_log: list,
    recommended_action: str
) -> str:
    log_id = str(uuid.uuid4())
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO escalation_logs
               (id, customer_id, customer_name, issue_summary,
                sentiment_trajectory, conversation_log, recommended_action)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (log_id, customer_id, customer_name, issue_summary,
             sentiment_trajectory, str(conversation_log), recommended_action)
        )
        await db.commit()
    return log_id

async def get_escalation_logs() -> list:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM escalation_logs ORDER BY created_at DESC LIMIT 20"
        ) as cursor:
            rows = await cursor.fetchall()
        return [dict(r) for r in rows]