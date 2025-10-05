import asyncio
import websockets
from datetime import datetime

CLIENTS = set()

async def handler(websocket):
    CLIENTS.add(websocket)
    try:
        print("client connected", websocket.remote_address)
        await websocket.send(f"[server] connected at {datetime.now().strftime('%H:%M:%S')}")
        async for message in websocket:
            peer = websocket.remote_address or ("?", "?")
            try:
                prefix = f"[client {peer[0]}:{peer[1]}]"
            except Exception:
                prefix = "[client]"
            payload = f"{prefix} {message}"

            dead = []
            for ws in list(CLIENTS):
                try:
                    await ws.send(payload)
                except Exception as e:
                    print("send failed:", e)
                    dead.append(ws)
            for ws in dead:
                CLIENTS.discard(ws)
    except Exception as e:
        print("handler error:", repr(e))
    finally:
        CLIENTS.discard(websocket)
        print("client disconnected", websocket.remote_address)

async def main():
    async with websockets.serve(handler, host="0.0.0.0", port=8765, ping_interval=20, ping_timeout=20):
        print("WebSocket server running on ws://localhost:8765 …")
        await asyncio.Future()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bye")
