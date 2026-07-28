import asyncio
import json
from typing import Dict, List, Any
from fastapi import WebSocket

class ConnectionManager:
    def __init__(self):
        # Maps website_id -> list of active client WebSockets
        self.active_clients: Dict[str, List[WebSocket]] = {}
        # Maps website_id -> list of active dashboard WebSockets
        self.active_dashboards: Dict[str, List[WebSocket]] = {}
        
        # Simple in-memory stats
        # website_id -> {"visitors": int, "events": int, "rageClicks": int, "idleAlerts": int, "chatConversations": int}
        self.stats: Dict[str, Dict[str, int]] = {}

    def _init_stats(self, website_id: str):
        if website_id not in self.stats:
            self.stats[website_id] = {
                "visitors": 0,
                "events": 0,
                "rageClicks": 0,
                "idleAlerts": 0,
                "chatConversations": 0,
            }
            self.active_clients[website_id] = []
            self.active_dashboards[website_id] = []

    async def connect_client(self, websocket: WebSocket, website_id: str):
        await websocket.accept()
        self._init_stats(website_id)
        self.active_clients[website_id].append(websocket)
        self.stats[website_id]["visitors"] += 1
        await self.broadcast_to_dashboard(website_id)

    def disconnect_client(self, websocket: WebSocket, website_id: str):
        if website_id in self.active_clients:
            if websocket in self.active_clients[website_id]:
                self.active_clients[website_id].remove(websocket)
                self.stats[website_id]["visitors"] = max(0, self.stats[website_id]["visitors"] - 1)
                asyncio.create_task(self.broadcast_to_dashboard(website_id))

    async def connect_dashboard(self, websocket: WebSocket, website_id: str):
        await websocket.accept()
        self._init_stats(website_id)
        self.active_dashboards[website_id].append(websocket)
        await self.send_stats(websocket, website_id)

    def disconnect_dashboard(self, websocket: WebSocket, website_id: str):
        if website_id in self.active_dashboards:
            if websocket in self.active_dashboards[website_id]:
                self.active_dashboards[website_id].remove(websocket)

    def record_event(self, website_id: str, event_type: str):
        self._init_stats(website_id)
        self.stats[website_id]["events"] += 1
        
        if event_type == "rage_click":
            self.stats[website_id]["rageClicks"] += 1
        elif event_type == "idle":
            self.stats[website_id]["idleAlerts"] += 1
            
        asyncio.create_task(self.broadcast_to_dashboard(website_id))

    async def send_stats(self, websocket: WebSocket, website_id: str):
        stats = self.stats.get(website_id, {
            "visitors": 0,
            "events": 0,
            "rageClicks": 0,
            "idleAlerts": 0,
            "chatConversations": 0,
        })
        try:
            await websocket.send_text(json.dumps(stats))
        except Exception:
            pass

    async def broadcast_to_dashboard(self, website_id: str):
        if website_id in self.active_dashboards:
            for connection in self.active_dashboards[website_id]:
                await self.send_stats(connection, website_id)

manager = ConnectionManager()
