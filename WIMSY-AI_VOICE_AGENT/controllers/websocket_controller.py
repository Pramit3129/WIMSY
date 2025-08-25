from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
import asyncio
import logging
from transciber import AssemblyAIStreamingTranscriber

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()


class WebSocketController:
    @staticmethod
    @router.websocket("/ws")
    async def websocket_endpoint(websocket: WebSocket):
        await websocket.accept()
        logger.info("WebSocket connection established")
        try:
            while True:
                data = await websocket.receive_text()
                logger.info(f"Received message: {data}")
                response_message = f"Echo: {data}"
                await websocket.send_text(response_message)
                logger.info(f"Sent response: {response_message}")
        except WebSocketDisconnect:
            logger.info("WebSocket client disconnected")
        except Exception as e:
            logger.error(f"WebSocket error: {str(e)}")
            await websocket.close()

    @staticmethod
    @router.websocket("/ws/audio")
    async def websocket_audio_endpoint(websocket: WebSocket):
        await websocket.accept()
        print("🎤 Client connected")

        loop = asyncio.get_running_loop()
        transcriber = AssemblyAIStreamingTranscriber(
            websocket, loop, sample_rate=16000)

        try:
            while True:
                data = await websocket.receive_bytes()
                transcriber.stream_audio(data)

        except Exception as e:
            print(f"⚠️ WebSocket connection closed: {e}")

        finally:
            transcriber.close()

    @staticmethod
    @router.get("/health")
    async def health_check():
        return HTMLResponse(content="<h1>Service is running fully fit 📈 </h1>", status_code=200)
