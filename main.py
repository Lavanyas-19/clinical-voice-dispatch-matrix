import os
import sys
from pathlib import Path
import sqlite3
import json
DB_FILE = os.path.join("data", "platform_history.db")

def verify_and_boot_db():
    """Ensures the directory and database table ledger exist on server startup."""
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # Check what columns currently exist
    cursor.execute("PRAGMA table_info(encounters)")
    columns = [col[1] for col in cursor.fetchall()]

    # If the table has the old schema (id TEXT, payload TEXT), drop and recreate
    if columns and "payload" in columns and "patient_name" not in columns:
        print("[DATABASE MIGRATION] Old schema detected — upgrading to named-column schema...")
        cursor.execute("DROP TABLE IF EXISTS encounters")

    # Create the correct schema used by orchestration/routes.py
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS encounters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_name TEXT,
            raw_transcript TEXT,
            structured_clinical_data TEXT,
            local_ml_triage_assessment TEXT,
            clinical_insights_report TEXT,
            assigned_nurse_id TEXT,
            assigned_nurse_tag TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()
    print("[DATABASE CHECK] platform_history.db linked and initialized safely.")

# Run the check immediately when main.py is loaded by Uvicorn
verify_and_boot_db()
# 📂 Force Python to recognize the apps folder path before any internal imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "apps", "clinical_nlp")))

import logging
from fastapi import FastAPI, status, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# 🌟 FIX: Use the exact class name from your pipeline.py file!
from pipeline import ClinicalNLPExtractionEngine

app = FastAPI()
pipeline = ClinicalNLPExtractionEngine()  # 🌟 FIX: Initialize it here too!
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
    allow_origins=["*"],  # Allows your Swagger UI browser space to connect without blocks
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
    # 💾 SAVE DIRECTLY INTO YOUR EXISTING DB FILE WITH EXACT SCHEMA
        try:
            import time
            import os
            import sqlite3
            import json

            BASE_DIR = os.path.dirname(os.path.abspath(__file__))
            db_locator = os.path.join(BASE_DIR, "data", "platform_history.db")
            
            # Re-verify folder configuration structures exist on local disk
            os.makedirs(os.path.dirname(db_locator), exist_ok=True)
            
            conn = sqlite3.connect(db_locator)
            cursor = conn.cursor()
            
            # Ensure table layout matches schema precisely
            cursor.execute("CREATE TABLE IF NOT EXISTS encounters (id TEXT PRIMARY KEY, payload TEXT)")
            
            # Standardize unified response payload format structure object
            response_payload = {
                "success": True,
                "id": f"pat_{int(time.time())}",
                "transcript": payload.transcript_text if hasattr(payload, 'transcript_text') else insights.get("transcript", ""), # type: ignore
                "structured_clinical_data": insights.get("structured_clinical_data"),# type: ignore
                "localMlTriageAssessment": insights.get("localMlTriageAssessment"), # type: ignore
                "clinical_insights_report": insights.get("clinical_insights_report")# type: ignore
            }
            
            # Serialize payload array data map accurately to disk log tracks
            cursor.execute(
                "INSERT OR REPLACE INTO encounters (id, payload) VALUES (?, ?)",
                (response_payload["id"], json.dumps(response_payload))
            )
            conn.commit()
            conn.close()
            print("[SUCCESS] Encounter saved securely to platform_history.db with unified schema!")
        except Exception as db_err:
            print(f"[DATABASE SAVE ROUTINE CRASHED]: {db_err}")
# 🔄 ADD THIS NEW ENDPOINT SO THE FRONTEND CAN DOWNLOAD PAST REFRESH DATA
@app.get("/api/encounters")
async def get_all_permanent_encounters():
    """Legacy endpoint — redirects to the correct history data."""
    try:
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        db_locator = os.path.join(BASE_DIR, "data", "platform_history.db")
        os.makedirs(os.path.dirname(db_locator), exist_ok=True)

        conn = sqlite3.connect(db_locator)
        cursor = conn.cursor()

        cursor.execute("PRAGMA table_info(encounters)")
        columns = [col[1] for col in cursor.fetchall()]

        if "patient_name" not in columns:
            conn.close()
            return {"success": True, "encounters": []}

        cursor.execute("SELECT id, patient_name, local_ml_triage_assessment, timestamp FROM encounters ORDER BY id DESC")
        rows = cursor.fetchall()
        conn.close()

        history = []
        for row in rows:
            try:
                triage = json.loads(row[2]) if row[2] else {}
            except Exception:
                triage = {}
            history.append({
                "id": row[0],
                "patient_name": row[1] or "Unknown Patient",
                "predicted_tier": triage.get("predicted_tier", "STANDARD"),
                "timestamp": row[3]
            })

        return {"success": True, "encounters": history}

    except Exception as e:
        return {"success": False, "encounters": []}
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)