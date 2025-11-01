from fastapi import FastAPI, WebSocket
import asyncio
from backend import BedrockStreamManager

app = FastAPI()
manager = BedrockStreamManager()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    await manager.initialize_stream()

    try:
        while True:
            data = await websocket.receive_text()
            await manager.send_raw_event(data)
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        await websocket.close()
