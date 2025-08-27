from fastapi import APIRouter
from controllers.websocket_controller import router as websocket_router

# Create main router
router = APIRouter()

# Include websocket controller routes
router.include_router(websocket_router)
