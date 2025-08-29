from fastapi import APIRouter
from controllers.websocket_controller import router as websocket_router
from pydantic import BaseModel
import config

class Keys(BaseModel):
    GeminiKey: str
    MurfKey: str
    AssemblyKey: str
    TavilyKey: str
    OpenWeatherKey: str

router = APIRouter()

@router.post("/keys")
async def get_keys(API: Keys):
    if(API.GeminiKey == "" or API.MurfKey == "" or API.AssemblyKey == "" or API.TavilyKey == "" or API.OpenWeatherKey == ""):
        return {"accept": False, "error": "All API keys must be provided", "status_code": 400}
    
    # Store the keys in our global store
    config.set_api_key("gemini", API.GeminiKey)
    config.set_api_key("murf", API.MurfKey)
    config.set_api_key("assembly", API.AssemblyKey)
    config.set_api_key("tavily", API.TavilyKey)
    config.set_api_key("openweather", API.OpenWeatherKey)
    
    print("API keys stored successfully")
    return {"accept": True, "status_code": 200}

router.include_router(websocket_router)
