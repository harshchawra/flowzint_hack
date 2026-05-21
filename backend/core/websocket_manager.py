from fastapi import WebSocket
from typing import Dict, List
import json

class ConnectionManager:
    def __init__(self):
        self.customer_connections: Dict[str, WebSocket] = {}
        self.business_connections: List[WebSocket] = []

    async def connect_customer(self, websocket: WebSocket, customer_id: str):
        await websocket.accept()
        self.customer_connections[customer_id] = websocket

    async def connect_business(self, websocket: WebSocket):
        await websocket.accept()
        self.business_connections.append(websocket)

    def disconnect_customer(self, customer_id: str):
        if customer_id in self.customer_connections:
            del self.customer_connections[customer_id]

    def disconnect_business(self, websocket: WebSocket):
        if websocket in self.business_connections:
            self.business_connections.remove(websocket)

    async def send_to_customer(self, customer_id: str, data: dict):
        if customer_id in self.customer_connections:
            ws = self.customer_connections[customer_id]
            try:
                await ws.send_json(data)
            except Exception:
                self.disconnect_customer(customer_id)

    async def broadcast_to_business(self, data: dict):
        disconnected = []
        for ws in self.business_connections:
            try:
                await ws.send_json(data)
            except Exception:
                disconnected.append(ws)
        for ws in disconnected:
            self.disconnect_business(ws)

    async def notify_business(self, event_type: str, payload: dict):
        await self.broadcast_to_business({
            "event": event_type,
            "data": payload
        })

manager = ConnectionManager()