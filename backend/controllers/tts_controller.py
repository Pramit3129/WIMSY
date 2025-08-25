from fastapi import APIRouter
from fastapi.responses import JSONResponse
from models import TextToSpeechRequest
from services.tts_service import TTSService

router = APIRouter()


class TTSController:
    def __init__(self):
        self.tts_service = TTSService()

    @router.post('/server')
    async def generate_tts(self, request: TextToSpeechRequest):
        try:
            audio_url = self.tts_service.generate_speech(
                text=request.text,
                voice_id=request.voice_id,
                style=request.style
            )
            return JSONResponse(content={"audioUrl": audio_url}, status_code=200)

        except ValueError as e:
            return JSONResponse(content={"error": str(e)}, status_code=500)
        except Exception as e:
            return JSONResponse(content={"error": str(e)}, status_code=500)


# Create instance to register routes
tts_controller = TTSController()
