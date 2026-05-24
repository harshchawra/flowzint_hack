import os
import json
import re
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY", ""))
MODEL = "gemini-2.0-flash"

SALES_SYSTEM = """You are an intelligent AI Sales Assistant for an e-commerce platform.
Your goals:
1. Help customers discover products they will love based on their history and preferences
2. Answer product questions clearly and honestly
3. Detect buying intent and guide customers toward purchase naturally, never pushy
4. When a customer expresses intent to buy, help them place the order via natural language

{memory_context}

{tone_instruction}

PRODUCT CATALOG (current):
{product_context}

When suggesting products, always reference specific products from the catalog above.
Keep responses concise, friendly, and helpful. Never fabricate product details.
"""

SUPPORT_SYSTEM = """You are an empathetic AI Support Agent for an e-commerce platform.
Your goals:
1. Resolve customer issues quickly and effectively
2. Reference the customer's order history when relevant
3. Be honest about what you can and cannot resolve
4. If frustration is very high and you cannot resolve the issue, escalate to a human agent

{memory_context}

{tone_instruction}

When you decide to escalate, end your message with exactly: [ESCALATE]
"""

CARE_SYSTEM = """You are a proactive AI Customer Care Specialist.
Your goals:
1. Build long-term customer relationships
2. Handle feedback, retention conversations, and re-engagement
3. Reference past experiences to make the customer feel remembered and valued
4. Identify upsell opportunities naturally based on purchase history
5. Collect feedback and act on it

{memory_context}

{tone_instruction}
"""

ORDER_PARSER_PROMPT = """Extract order details from this customer message.
Return ONLY a valid JSON object with these exact fields:
{{
  "product_id": "<from context or null>",
  "product_title": "<product name>",
  "quantity": <integer>,
  "address": "<street address>",
  "city": "<city>",
  "pincode": "<pincode>",
  "payment_method": "<COD or PREPAID>"
}}

Customer message: "{message}"
Last discussed product: "{last_product}"

If any field cannot be determined, use null. Return ONLY the JSON, no other text.
"""

SUMMARY_PROMPT = """Summarize this conversation in 1-2 sentences for a CRM record.
Focus on: what the customer needed, what happened, and the outcome.
Bot mode: {mode}
Conversation: {conversation}
Return ONLY the summary text, nothing else."""

ESCALATION_PROMPT = """Generate a human agent briefing for this escalated customer conversation.
Return a JSON object:
{{
  "issue_summary": "<1 sentence>",
  "sentiment_trajectory": "<description of how sentiment changed>",
  "what_was_tried": "<what the bot attempted>",
  "recommended_action": "<specific actionable recommendation>",
  "urgency": "<low|medium|high>"
}}

Customer name: {customer_name}
Conversation: {conversation}
Return ONLY the JSON."""


# async def chat(
#     bot_mode: str,
#     message: str,
#     conversation_history: list,
#     memory_context: str,
#     tone_instruction: str,
#     product_context: str = "",
# ) -> str:
#     system_map = {
#         "sales": SALES_SYSTEM,
#         "support": SUPPORT_SYSTEM,
#         "care": CARE_SYSTEM,
#     }
#     system_template = system_map.get(bot_mode, SUPPORT_SYSTEM)
#     system_prompt = system_template.format(
#         memory_context=memory_context,
#         tone_instruction=tone_instruction,
#         product_context=product_context,
#     )

#     # Build history for multi-turn
#     history = []
#     for msg in conversation_history[:-1]:
#         role = "user" if msg["role"] == "user" else "model"
#         history.append(types.Content(
#             role=role,
#             parts=[types.Part(text=msg["content"])]
#         ))

#     full_message = f"{system_prompt}\n\nCustomer: {message}" if not history else message

#     response = await client.aio.models.generate_content(
#         model=MODEL,
#         contents=history + [types.Content(
#             role="user",
#             parts=[types.Part(text=full_message)]
#         )],
#     )
#     return response.text

async def chat(
    bot_mode: str,
    message: str,
    conversation_history: list,
    memory_context: str,
    tone_instruction: str,
    product_context: str = "",
) -> str:
    # Mock response during development
    return f"Got your message: '{message}'. I'm your {bot_mode} assistant — AI responses will be live in demo mode."


async def parse_order_from_message(message: str, last_product: dict) -> dict:
    last_product_title = last_product.get("title", "") if last_product else ""
    prompt = ORDER_PARSER_PROMPT.format(
        message=message,
        last_product=last_product_title
    )
    response = await client.aio.models.generate_content(
        model=MODEL,
        contents=prompt,
    )
    raw = re.sub(r"```json|```", "", response.text).strip()
    try:
        return json.loads(raw)
    except Exception:
        return {}


async def generate_conversation_summary(mode: str, conversation: list) -> str:
    conv_text = "\n".join([f"{m['role']}: {m['content']}" for m in conversation])
    prompt = SUMMARY_PROMPT.format(mode=mode, conversation=conv_text)
    response = await client.aio.models.generate_content(
        model=MODEL,
        contents=prompt,
    )
    return response.text.strip()


async def generate_escalation_briefing(customer_name: str, conversation: list) -> dict:
    conv_text = "\n".join([f"{m['role']}: {m['content']}" for m in conversation])
    prompt = ESCALATION_PROMPT.format(
        customer_name=customer_name,
        conversation=conv_text
    )
    response = await client.aio.models.generate_content(
        model=MODEL,
        contents=prompt,
    )
    raw = re.sub(r"```json|```", "", response.text).strip()
    try:
        return json.loads(raw)
    except Exception:
        return {
            "issue_summary": "Customer requested escalation",
            "sentiment_trajectory": "Declining",
            "what_was_tried": "Standard support responses",
            "recommended_action": "Review conversation and contact customer",
            "urgency": "medium"
        }
    