import httpx
from typing import List

BASE_URL = "https://fakestoreapi.com"

def _parse_product(item: dict) -> dict:
    return {
        "id": str(item["id"]),
        "title": item["title"],
        "description": item.get("description", ""),
        "tags": [item.get("category", "general")],
        "price": round(item["price"] * 83, 2),  # USD to INR
        "currency": "INR",
        "image": item.get("image", ""),
        "image_alt": item["title"],
        "variants": [
            {
                "id": f"v{item['id']}",
                "title": "Default",
                "price": round(item["price"] * 83, 2),
                "available": True,
            }
        ],
    }

async def fetch_products(limit: int = 12, query: str = "") -> List[dict]:
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{BASE_URL}/products?limit={limit}")
            items = response.json()
            products = [_parse_product(i) for i in items]
            if query:
                query_lower = query.lower()
                filtered = [
                    p for p in products
                    if query_lower in p["title"].lower()
                    or query_lower in p["description"].lower()
                    or any(query_lower in t for t in p["tags"])
                    or any(t in query_lower for t in p["tags"])
                ]
                # If nothing matches, return all products
                return filtered if filtered else products
            return products
    except Exception as e:
        print(f"FakeStore API error: {e}")
        return []

async def search_products(search_term: str, limit: int = 6) -> List[dict]:
    return await fetch_products(limit=20, query=search_term)

async def fetch_trending(limit: int = 6) -> List[dict]:
    return await fetch_products(limit=limit)