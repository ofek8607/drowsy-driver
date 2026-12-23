import asyncio
import json
import sys
from pathlib import Path
import websockets

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from server.auth import auth_or_create_user


async def handle_client(ws):
    try:
        async for raw in ws:
            if not isinstance(raw, str):
                continue

            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                await ws.send(json.dumps({"type": "auth_error", "reason": "INVALID_JSON"}))
                continue

            if data.get("type") != "auth":
                await ws.send(json.dumps({"type": "auth_error", "reason": "EXPECTED_AUTH"}))
                continue

            username = (data.get("username") or "").strip()
            password = data.get("password") or ""
            if not username or not password:
                await ws.send(json.dumps({"type": "auth_error", "reason": "MISSING_FIELDS"}))
                continue

            try:
                user_id, created = auth_or_create_user(username, password)
            except ValueError:
                await ws.send(json.dumps({"type": "auth_error", "reason": "BAD_CREDENTIALS"}))
                continue

            await ws.send(json.dumps({
                "type": "auth_ok",
                "user_id": user_id,
                "username": username,
                "created": created,
            }))
    except websockets.ConnectionClosed:
        pass


async def main():
    async with websockets.serve(handle_client, "0.0.0.0", 8765):
        print("Auth WebSocket server listening on ws://0.0.0.0:8765")
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())