from fastapi import APIRouter
from controllers.websocket_controller import router as websocket_router
from controllers.tts_controller import router as tts_router
from controllers.transcription_controller import router as transcription_router
from controllers.llm_controller import router as llm_router

# Create main router
router = APIRouter()

# Include all controller routes
router.include_router(websocket_router)
router.include_router(tts_router)
router.include_router(transcription_router)
router.include_router(llm_router)
