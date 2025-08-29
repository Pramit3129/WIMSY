from fastapi import FastAPI, Request
import uvicorn
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv
from api_routes import router
import os

# Create FastAPI app with metadata
app = FastAPI(
    title="WIMSY - AI Voice Agent",
    description="A friendly Orange cat voice assistant for trip planning",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

load_dotenv()

# Setup static files serving
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup Jinja2 templates
templates = Jinja2Templates(directory="templates")

# Configure CORS for production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your domain
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],  
)

app.include_router(router)

# Root route to serve the main page
@app.get("/")
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# Health check endpoint for deployment
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "WIMSY Voice Agent"}

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=False)
