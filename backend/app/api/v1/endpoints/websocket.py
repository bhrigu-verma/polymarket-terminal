"""
WebSocket API endpoints.
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, Set
import json
import asyncio


router = APIRouter()


# WebSocket connection manager
class ConnectionManager:
    """Manages WebSocket connections."""

    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {
            "markets": set(),
            "portfolio": set(),
            "whales": set(),
            "arbitrage": set(),
        }

    async def connect(self, websocket: WebSocket, channel: str):
        """Connect a WebSocket to a channel."""
        await websocket.accept()
        if channel not in self.active_connections:
            self.active_connections[channel] = set()
        self.active_connections[channel].add(websocket)

    def disconnect(self, websocket: WebSocket, channel: str):
        """Disconnect a WebSocket from a channel."""
        if channel in self.active_connections:
            self.active_connections[channel].discard(websocket)

    async def broadcast(self, channel: str, message: dict):
        """Broadcast message to all connections in a channel."""
        if channel in self.active_connections:
            disconnected = set()
            for connection in self.active_connections[channel]:
                try:
                    await connection.send_json(message)
                except Exception:
                    disconnected.add(connection)

            # Clean up disconnected clients
            for conn in disconnected:
                self.disconnect(conn, channel)


manager = ConnectionManager()


@router.websocket("/ws/{channel}")
async def websocket_endpoint(websocket: WebSocket, channel: str):
    """
    WebSocket endpoint for real-time updates.

    Channels:
    - markets: Real-time market data
    - portfolio: Portfolio updates
    - whales: Whale activity alerts
    - arbitrage: Arbitrage opportunities
    """
    valid_channels = ["markets", "portfolio", "whales", "arbitrage"]
    if channel not in valid_channels:
        await websocket.close(code=4004, reason="Invalid channel")
        return

    await manager.connect(websocket, channel)

    try:
        # Send welcome message
        await websocket.send_json({
            "type": "connected",
            "channel": channel,
            "message": f"Connected to {channel} channel"
        })

        # Keep connection alive and handle incoming messages
        while True:
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=30)
                message = json.loads(data)

                # Handle ping/pong
                if message.get("type") == "ping":
                    await websocket.send_json({"type": "pong"})

            except asyncio.TimeoutError:
                # Send keep-alive ping
                await websocket.send_json({"type": "ping"})

    except WebSocketDisconnect:
        manager.disconnect(websocket, channel)
    except Exception as e:
        manager.disconnect(websocket, channel)


@router.websocket("/ws")
async def websocket_default(websocket: WebSocket):
    """Default WebSocket endpoint with channel selection."""
    await websocket.accept()

    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)

            channel = message.get("channel", "markets")
            await manager.connect(websocket, channel)

    except WebSocketDisconnect:
        pass
