from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import asyncio
import json
import random

from backend.services.data_service import get_dashboard

router = APIRouter()


class ConnectionManager:

    def __init__(self):
        self.connections = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.connections:
            self.connections.remove(websocket)

    async def broadcast(self, message):
        dead = []

        for ws in self.connections:
            try:
                await ws.send_text(json.dumps(message))
            except:
                dead.append(ws)

        for ws in dead:
            self.disconnect(ws)


manager = ConnectionManager()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):

    await manager.connect(websocket)

    try:

        while True:

            dashboard = get_dashboard()

            dashboard["live_sales"] = random.randint(10, 100)

            dashboard["live_alert"] = random.choice([
                "No Threat",
                "Sales Spike",
                "Customer Surge",
                "Suspicious Transaction"
            ])

            await websocket.send_text(
                json.dumps(dashboard)
            )

            await asyncio.sleep(5)

    except WebSocketDisconnect:

        manager.disconnect(websocket)