import os
import sys
from pathlib import Path
import logging
from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from pipeline import ClinicalNLPPipeline
app = FastAPI()
pipeline = ClinicalNLPPipeline()
# ==============================================================================
# FORCE ENVIRONMENT REGISTER FOR FFMPEG SUBPROCESSES ON WINDOWS
# ==============================================================================
ffmpeg_path = r"C:\Users\User\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Scu"
if ffmpeg_path not in os.environ["PATH"]:
    os.environ["PATH"] += os.pathsep + ffmpeg_path
# ==============================================================================

# Force Python to recognize the root folder for modular microservice imports
root_path = Path(__file__).resolve().parent
if str(root_path) not in sys.path:
    sys.path.insert(0, str(root_path))

from config.settings import settings
from apps.audio_processing.routes import router as audio_router
from apps.orchestration.routes import router as orchestration_router

# Defining logger globally for uvicorn process discovery
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("uvicorn.error")
class TranscriptRequest(BaseModel):
    transcript_text: str
# 1. Initialize FastAPI instance with clean platform metadata
app = FastAPI(
    title="Voice-to-Insight Clinical Triage Platform Engine",
    description="Local service orchestration coordinating sound capture processing, ML classification vectors, and Ollama reasoning structures.",
    version="1.0.0"
)

# 2. Configure Cross-Origin Resource Sharing (CORS) 
# This explicitly allows your local Next.js frontend (running on port 3000) to communicate with this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"],
)

# Configure CORS Policies to link Next.js (Port 3000) securely to FastAPI (Port 8000)
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registering isolated Microservice Routers to Gateway Matrix
app.include_router(audio_router)
app.include_router(orchestration_router)

@app.on_event("startup")
def startup_event():
    """Triggers custom operations during system boot cycles."""
    print("[SYSTEM STARTUP] Booting operational subsystems...")
    print("\n========================================================")
    print("[API DISCOVERY LOG] ACTIVE PATH MAP MATCH MATRIX:")
    print("========================================================")
    for route in app.routes:
        if hasattr(route, "path"):
            methods = getattr(route, "methods", None)
            print(f" -> {list(methods) if methods else ['GET']} {route.path}")
    print("========================================================\n")

@app.get("/", status_code=status.HTTP_200_OK)
async def root_health_check():
    """System Reliability Gateway Health Check."""
    return {
        "status": "operational",
        "services": {
            "api_gateway": "healthy",
            "audio_processing": "operational",
            "orchestration_layer": "active"
        }
    }
@app.post("/api/process-transcript")
async def process_transcript(payload: TranscriptRequest):
    try:
        # Call your pipeline execution wrapper cleanly
        insights = await pipeline.extract_clinical_entities(payload.transcript_text)
        
        # 🔥 CRITICAL FIX: Make sure the response root structure matches exactly what your frontend reads
        return {
            "success": True,
            "session_data": insights # This carries the clinical_insights_report dict
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)