import os
import re
import json
import sqlite3
from fastapi import APIRouter, UploadFile, File, HTTPException, status, Query, Body
from apps.orchestration.pipeline import ClinicalWorkflowOrchestrator
from apps.audio_processing.pipeline import AudioProcessingPipeline

# Initialize the router for our master workflow layer
router = APIRouter(prefix="/api/v1/platform", tags=["Master Platform Workflow"])

# Instantiate our workflow manager controller engines
orchestrator = ClinicalWorkflowOrchestrator()
audio_pipeline = AudioProcessingPipeline()

# Define the absolute local path directories matching our storage architecture
UPLOAD_DIR = os.path.join(os.getcwd(), "data")
DB_PATH = os.path.join(os.getcwd(), "data", "platform_history.db")

@router.post("/process-voice", status_code=status.HTTP_200_OK)
async def process_clinical_voice_stream(file: UploadFile = File(...)):
    """
    The Ultimate 'One-Hit' Ingestion Endpoint.
    Ingests a raw voice clip, transcribes it using local Whisper, 
    routes it through the ML/AI decision matrix, allocates the correct 
    nursing workspace queue, and logs to SQLite.
    """
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No valid file object packet discovered in stream transfer payload."
        )

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    temp_file_path = os.path.join(UPLOAD_DIR, file.filename)

    try:
        print(f"[MASTER GATEWAY] Ingesting workflow request stream track: {file.filename}")
        
        # Save the uploaded binary audio data safely to the temp path
        with open(temp_file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)

        # 1. DYNAMIC TRANSCRIPTION STEP: Call Whisper to extract what you actually spoke!
        print(f"[ORCHESTRATION] Forwarding stream to local OpenAI Whisper pipeline...")
        transcribed_text = await audio_pipeline.transcribe_audio(temp_file_path)
        
        if not transcribed_text.strip():
            transcribed_text = "No clear spoken clinical audio text could be captured by the engine."

        # 2. DYNAMIC INTELLIGENCE STEP: Pass the true text transcript into the ML matrix modules
        print(f"[ORCHESTRATION] Processing transcript text through analytical model matrices...")
        complete_analysis_payload = await orchestrator.process_voice_to_insight(transcribed_text)
        
        # 3. PERSISTENCE LAYER: Cache transaction history records locally inside SQLite3
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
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
            
            # Simple fallback parsers for historical indexing tracking
            p_name = "Unknown Patient"
            if "patient named" in transcribed_text.lower():
                match = re.search(r"patient named ([A-Za-z0-9_]+)", transcribed_text, re.IGNORECASE)
                if match:
                    p_name = match.group(1)

            cursor.execute("""
                INSERT INTO encounters (
                    patient_name, raw_transcript, structured_clinical_data, 
                    local_ml_triage_assessment, clinical_insights_report, 
                    assigned_nurse_id, assigned_nurse_tag
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                p_name,
                transcribed_text,
                json.dumps(complete_analysis_payload.get("structured_clinical_data", {})),
                json.dumps(complete_analysis_payload.get("localMlTriageAssessment", {})),
                json.dumps(complete_analysis_payload.get("clinical_insights_report", {})),
                complete_analysis_payload.get("assigned_nurse_id", "nurse_01"),
                complete_analysis_payload.get("assigned_nurse_tag", "Nurse 1 (General Triage)")
            ))
            conn.commit()
            conn.close()
            print("[ORCHESTRATION SQL] Operational logs stored safely in history ledger database.")
        except Exception as sql_err:
            print(f"[ORCHESTRATION SQL WARNING] History tracking database skip: {sql_err}")

        return complete_analysis_payload

    except Exception as e:
        print(f"[MASTER ERROR] Core orchestration sequence collapsed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal system pipeline breakdown within workflow gateway: {str(e)}"
        )
        
    finally:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
            print("[MASTER GATEWAY] Temporary operational disk trace wiped successfully.")

@router.get("/history", status_code=status.HTTP_200_OK)
def fetch_platform_history_logs():
    """
    Fetches full historical list summary cards directly from the legacy encounters
    table to make sure the frontend sidebar syncs instantly!
    """
    if not os.path.exists(DB_PATH):
        return []

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT id, patient_name, local_ml_triage_assessment, timestamp FROM encounters ORDER BY id DESC")
        rows = cursor.fetchall()
        conn.close()

        history_list = []
        for row in rows:
            try:
                triage_json = json.loads(row[2]) if row[2] else {}
                predicted_tier = triage_json.get("predicted_tier", "Standard")
            except:
                predicted_tier = "Standard"

            history_list.append({
                "id": row[0],
                "patient_name": row[1] or "Unknown Patient",
                "predicted_tier": predicted_tier,
                "timestamp": row[3]
            })
        return history_list
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch tracking registry indexes: {str(e)}")

@router.get("/history/{encounter_id}", status_code=status.HTTP_200_OK)
def fetch_single_encounter_detail(encounter_id: int):
    """
    Fetches deep analytical payload matrices for a specific single encounter historical row ID.
    """
    if not os.path.exists(DB_PATH):
        raise HTTPException(status_code=404, detail="Relational database ledger file not found.")

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, timestamp, patient_name, raw_transcript, 
                   structured_clinical_data, local_ml_triage_assessment, 
                   clinical_insights_report, assigned_nurse_id, assigned_nurse_tag 
            FROM encounters WHERE id = ?
        """, (encounter_id,))
        row = cursor.fetchone()
        conn.close()

        if not row:
            raise HTTPException(status_code=404, detail=f"Patient encounter history record #{encounter_id} not discovered.")

        return {
            "id": row[0],
            "timestamp": row[1],
            "patient_name": row[2],
            "raw_transcript": row[3],
            "structured_clinical_data": json.loads(row[4]) if row[4] else {},
            "local_ml_triage_assessment": json.loads(row[5]) if row[5] else {},
            "clinical_insights_report": json.loads(row[6]) if row[6] else {},
            "assigned_nurse_id": row[7],
            "assigned_nurse_tag": row[8]
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database aggregation collapse on historical evaluation node: {str(e)}")