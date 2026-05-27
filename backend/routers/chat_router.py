import json
import uuid
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from core.websocket_manager import manager
from services import memory_service, gemini_service, sentiment_service, order_service, shopify_service
from services.order_service import place_order as _place_order

router = APIRouter()

sessions: dict = {}

class LoginRequest(BaseModel):
    name: str
    email: str

@router.post("/auth/login")
async def login(req: LoginRequest):
    customer = await memory_service.get_or_create_customer(req.name, req.email)
    return {
        "customer_id": customer["id"],
        "name": customer["name"],
        "is_new": not customer.get("location")
    }

class OrderRequest(BaseModel):
    customer_id: str
    product_id: str
    product_title: str
    product_price: float
    quantity: int
    address: str
    city: str
    pincode: str
    payment_method: str = 'COD'

@router.post("/orders/place")
async def place_order_endpoint(req: OrderRequest):
    order = await _place_order(
        customer_id=req.customer_id,
        product_id=req.product_id,
        product_title=req.product_title,
        product_price=req.product_price,
        quantity=req.quantity,
        address=req.address,
        city=req.city,
        pincode=req.pincode,
        payment_method=req.payment_method,
    )
    await manager.notify_business("new_order", {
        "order": order,
        "customer_id": req.customer_id,
    })
    return order


@router.get("/products")
async def get_products(query: str = ""):
    if query:
        products = await shopify_service.search_products(query)
    else:
        products = await shopify_service.fetch_trending()
    return {"products": products}

@router.websocket("/ws/chat/{customer_id}")
async def chat_websocket(websocket: WebSocket, customer_id: str):
    await manager.connect_customer(websocket, customer_id)

    sessions[customer_id] = {
        "last_product": None,
        "bot_mode": "sales",
        "sentiment_scores": [],
        "conversation": [],
    }

    profile = await memory_service.get_customer_profile(customer_id)
    await manager.notify_business("customer_connected", {
        "customer_id": customer_id,
        "customer_name": profile["name"] if profile else "Unknown",
        "bot_mode": "sales",
    })

    try:
        while True:
            raw = await websocket.receive_text()
            data = json.loads(raw)
            message = data.get("message", "")
            bot_mode = data.get("bot_mode", "sales")
            last_product_data = data.get("last_product", None)

            # Reinitialize session if wiped by server reload
            if customer_id not in sessions:
                sessions[customer_id] = {
                    "last_product": None,
                    "bot_mode": "sales",
                    "sentiment_scores": [],
                    "conversation": [],
                }

            sessions[customer_id]["bot_mode"] = bot_mode
            if last_product_data:
                sessions[customer_id]["last_product"] = last_product_data

            sentiment_score = sentiment_service.quick_sentiment_score(message)
            sessions[customer_id]["sentiment_scores"].append(sentiment_score)
            await memory_service.save_message(
                customer_id, bot_mode, "user", message, sentiment_score
            )

            trajectory = sentiment_service.compute_sentiment_trajectory(
                sessions[customer_id]["sentiment_scores"]
            )
            tone_instruction = sentiment_service.get_tone_instruction(trajectory)

            churn_score = max(0.0, min(1.0, -trajectory["recent_average"] * 0.8 + 0.2))
            await memory_service.update_customer_churn_risk(customer_id, churn_score)

            await manager.notify_business("sentiment_update", {
                "customer_id": customer_id,
                "trajectory": trajectory,
                "churn_risk": churn_score,
                "bot_mode": bot_mode,
            })

            memory_context = await memory_service.build_memory_context(customer_id)
            history = await memory_service.get_conversation_history(customer_id, bot_mode)
            history.append({"role": "user", "content": message})

            product_context = ""
            if bot_mode == "sales":
                products = await shopify_service.fetch_trending(limit=6)
                product_context = "\n".join([
                    f"- {p['title']} | ₹{p['price']} | ID: {p['id']}"
                    for p in products
                ])

            order_keywords = [
                "buy", "order", "purchase", "deliver", "cod",
                "address", "pincode", "want this", "i'll take"
            ]
            is_order_intent = any(kw in message.lower() for kw in order_keywords)

            if is_order_intent and bot_mode == "sales":
                last_product = sessions[customer_id].get("last_product")
                parsed_order = await gemini_service.parse_order_from_message(
                    message, last_product
                )

                if parsed_order and parsed_order.get("pincode") and parsed_order.get("address"):
                    product_id = parsed_order.get("product_id") or (
                        last_product["id"] if last_product else "unknown"
                    )
                    product_title = parsed_order.get("product_title") or (
                        last_product["title"] if last_product else "Product"
                    )
                    product_price = last_product["price"] if last_product else 0.0

                    order = await order_service.place_order(
                        customer_id=customer_id,
                        product_id=product_id,
                        product_title=product_title,
                        product_price=product_price,
                        quantity=parsed_order.get("quantity", 1),
                        address=parsed_order.get("address", ""),
                        city=parsed_order.get("city", ""),
                        pincode=parsed_order.get("pincode", ""),
                        payment_method=parsed_order.get("payment_method", "COD"),
                    )

                    if parsed_order.get("city"):
                        await memory_service.update_customer_location(
                            customer_id, parsed_order["city"]
                        )

                    await manager.notify_business("new_order", {
                        "order": order,
                        "customer_id": customer_id,
                        "customer_name": profile["name"] if profile else "Customer",
                    })

                    await websocket.send_json({
                        "type": "order_confirmed",
                        "message": (
                            f"🎉 Order placed successfully!\n\n"
                            f"**Order ID:** {order['order_id']}\n"
                            f"**Product:** {order['product_title']}\n"
                            f"**Price:** ₹{order['product_price']}\n"
                            f"**Delivery:** {order['delivery_address']}, "
                            f"{order['city']} - {order['pincode']}\n"
                            f"**Payment:** {order['payment_method']}\n"
                            f"**Estimated Delivery:** {order['estimated_delivery']}"
                        ),
                        "order": order,
                    })
                    continue

            ai_response = await gemini_service.chat(
                bot_mode=bot_mode,
                message=message,
                conversation_history=history,
                memory_context=memory_context,
                tone_instruction=tone_instruction,
                product_context=product_context,
            )

            await memory_service.save_message(
                customer_id, bot_mode, "assistant", ai_response
            )

            should_escalate = (
                "[ESCALATE]" in ai_response or trajectory.get("escalate", False)
            )
            clean_response = ai_response.replace("[ESCALATE]", "").strip()

            if should_escalate and bot_mode == "support":
                full_convo = await memory_service.get_conversation_history(
                    customer_id, "support", limit=30
                )
                briefing = await gemini_service.generate_escalation_briefing(
                    customer_name=profile["name"] if profile else "Customer",
                    conversation=full_convo
                )
                log_id = await order_service.save_escalation_log(
                    customer_id=customer_id,
                    customer_name=profile["name"] if profile else "Customer",
                    issue_summary=briefing.get("issue_summary", ""),
                    sentiment_trajectory=briefing.get("sentiment_trajectory", ""),
                    conversation_log=full_convo,
                    recommended_action=briefing.get("recommended_action", ""),
                )
                await manager.notify_business("escalation_alert", {
                    "log_id": log_id,
                    "customer_id": customer_id,
                    "customer_name": profile["name"] if profile else "Customer",
                    "briefing": briefing,
                })

            await manager.notify_business("new_message", {
                "customer_id": customer_id,
                "role": "assistant",
                "content": clean_response,
                "bot_mode": bot_mode,
                "sentiment_score": sentiment_score,
            })

            await websocket.send_json({
                "type": "message",
                "message": clean_response,
                "sentiment": trajectory,
                "escalated": should_escalate,
            })

    except WebSocketDisconnect:
        manager.disconnect_customer(customer_id)
        await manager.notify_business(
            "customer_disconnected", {"customer_id": customer_id}
        )
        sessions.pop(customer_id, None)