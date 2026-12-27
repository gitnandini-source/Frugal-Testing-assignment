import asyncio, json, random
import websockets

async def handler(ws):
    price = 100.0
    for i in range(100):
        price += random.uniform(-2, 2)
        payload = {"price": "1e+7", "corrupt": True} if i == 50 else {"price": price}
        await ws.send(json.dumps(payload))
        await asyncio.sleep(0.5)

async def main():
    async with websockets.serve(handler, "localhost", 8765):
        print("WebSocket server running on ws://localhost:8765")
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
