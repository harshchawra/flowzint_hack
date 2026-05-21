import httpx
import os
from typing import List
from dotenv import load_dotenv

load_dotenv()

SHOPIFY_DOMAIN = os.getenv("SHOPIFY_STORE_DOMAIN", "")
SHOPIFY_TOKEN = os.getenv("SHOPIFY_STOREFRONT_ACCESS_TOKEN", "")
STOREFRONT_URL = f"https://{SHOPIFY_DOMAIN}/api/2024-01/graphql.json"

HEADERS = {
    "Content-Type": "application/json",
    "X-Shopify-Storefront-Access-Token": SHOPIFY_TOKEN,
}

PRODUCTS_QUERY = """
query GetProducts($first: Int!, $query: String) {
  products(first: $first, query: $query, sortKey: BEST_SELLING) {
    edges {
      node {
        id
        title
        description
        tags
        priceRange {
          minVariantPrice {
            amount
            currencyCode
          }
        }
        images(first: 1) {
          edges {
            node {
              url
              altText
            }
          }
        }
        variants(first: 5) {
          edges {
            node {
              id
              title
              price {
                amount
              }
              availableForSale
            }
          }
        }
      }
    }
  }
}
"""

def _parse_product(node: dict) -> dict:
    images = node.get("images", {}).get("edges", [])
    variants = node.get("variants", {}).get("edges", [])
    price = node.get("priceRange", {}).get("minVariantPrice", {})
    return {
        "id": node["id"].split("/")[-1],
        "gid": node["id"],
        "title": node["title"],
        "description": node.get("description", ""),
        "tags": node.get("tags", []),
        "price": float(price.get("amount", 0)),
        "currency": price.get("currencyCode", "INR"),
        "image": images[0]["node"]["url"] if images else None,
        "image_alt": images[0]["node"].get("altText", "") if images else "",
        "variants": [
            {
                "id": v["node"]["id"].split("/")[-1],
                "title": v["node"]["title"],
                "price": float(v["node"]["price"]["amount"]),
                "available": v["node"]["availableForSale"],
            }
            for v in variants
        ],
    }

async def fetch_products(limit: int = 12, query: str = "") -> List[dict]:
    if not SHOPIFY_DOMAIN or not SHOPIFY_TOKEN:
        return _mock_products()
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                STOREFRONT_URL,
                headers=HEADERS,
                json={"query": PRODUCTS_QUERY, "variables": {"first": limit, "query": query}},
            )
            data = response.json()
            edges = data.get("data", {}).get("products", {}).get("edges", [])
            return [_parse_product(e["node"]) for e in edges]
    except Exception as e:
        print(f"Shopify API error: {e} — falling back to mock data")
        return _mock_products()

async def search_products(search_term: str, limit: int = 6) -> List[dict]:
    return await fetch_products(limit=limit, query=f"title:{search_term}")

async def fetch_trending(limit: int = 6) -> List[dict]:
    return await fetch_products(limit=limit)

def _mock_products() -> List[dict]:
    return [
        {
            "id": "mock-001", "gid": "gid://shopify/Product/1",
            "title": "Wireless Earbuds Pro", "description": "Premium sound, 30hr battery life",
            "tags": ["electronics", "audio"], "price": 1799.0, "currency": "INR",
            "image": "https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=400",
            "image_alt": "Wireless Earbuds",
            "variants": [{"id": "v1", "title": "Default", "price": 1799.0, "available": True}]
        },
        {
            "id": "mock-002", "gid": "gid://shopify/Product/2",
            "title": "Smart Watch Series X", "description": "Health tracking, GPS, 7-day battery",
            "tags": ["electronics", "wearable"], "price": 4999.0, "currency": "INR",
            "image": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400",
            "image_alt": "Smart Watch",
            "variants": [{"id": "v2", "title": "Default", "price": 4999.0, "available": True}]
        },
        {
            "id": "mock-003", "gid": "gid://shopify/Product/3",
            "title": "Mechanical Keyboard TKL", "description": "RGB backlit, tactile switches",
            "tags": ["electronics", "peripherals"], "price": 2499.0, "currency": "INR",
            "image": "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=400",
            "image_alt": "Keyboard",
            "variants": [{"id": "v3", "title": "Default", "price": 2499.0, "available": True}]
        },
        {
            "id": "mock-004", "gid": "gid://shopify/Product/4",
            "title": "USB-C Hub 7-in-1", "description": "HDMI, USB 3.0, SD card, PD charging",
            "tags": ["electronics", "accessories"], "price": 1299.0, "currency": "INR",
            "image": "https://images.unsplash.com/photo-1625657799852-e1e4cf4c8e6d?w=400",
            "image_alt": "USB Hub",
            "variants": [{"id": "v4", "title": "Default", "price": 1299.0, "available": True}]
        },
        {
            "id": "mock-005", "gid": "gid://shopify/Product/5",
            "title": "Portable Power Bank 20000mAh", "description": "Fast charge, dual USB-C ports",
            "tags": ["electronics", "accessories"], "price": 999.0, "currency": "INR",
            "image": "https://images.unsplash.com/photo-1609592806596-b83b3f02a9e4?w=400",
            "image_alt": "Power Bank",
            "variants": [{"id": "v5", "title": "Default", "price": 999.0, "available": True}]
        },
        {
            "id": "mock-006", "gid": "gid://shopify/Product/6",
            "title": "Laptop Stand Adjustable", "description": "Ergonomic aluminum, universal fit",
            "tags": ["accessories", "productivity"], "price": 799.0, "currency": "INR",
            "image": "https://images.unsplash.com/photo-1593642632559-0c6d3fc62b89?w=400",
            "image_alt": "Laptop Stand",
            "variants": [{"id": "v6", "title": "Default", "price": 799.0, "available": True}]
        },
    ]