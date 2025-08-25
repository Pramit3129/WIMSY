from fastapi import APIRouter, UploadFile, File
from fastapi.responses import JSONResponse
from services.transcription_service import TranscriptionService
from services.file_service import FileService

router = APIRouter()


class TranscriptionController:
    def __init__(self):
        self.transcription_service = TranscriptionService()
        self.file_service = FileService()

    @router.post('/upload')
    async def upload_audio(self, audio: UploadFile = File(...)):
        print(f"Received file: {audio.filename}")
        try:
            file_content = await audio.read()
            file_path = self.file_service.save_file(audio.filename, file_content)
            return JSONResponse(
                content={"message": "File uploaded successfully", "filename": audio.filename}, 
                status_code=200
            )
        except Exception as e:
            return JSONResponse(content={"error": str(e)}, status_code=500)

    @router.post('/transcribe')
    async def transcribe_audio(self, audio: UploadFile = File(...)):
        try:
            audio_file = await audio.read()
            text = self.transcription_service.transcribe_audio(audio_file)
            return JSONResponse(content={"text": text}, status_code=200)

        except ValueError as e:
            return JSONResponse(content={"error": str(e)}, status_code=500)
        except Exception as e:
            return JSONResponse(content={"error": str(e)}, status_code=500)


# Create instance to register routes
transcription_controller = TranscriptionController()
