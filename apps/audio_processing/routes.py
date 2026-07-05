import os
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException, status
from pathlib import Path
from apps.audio_processing.pipeline import AudioProcessingPipeline

# Initializing the APIRouter for clean microservice isolation
router = APIRouter(prefix="/api/v1/audio", tags=["Audio Processing"])

# Instantiating our core pipeline processing engine instance
audio_pipeline = AudioProcessingPipeline()

# Resolving the path to the centralized data folder
DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"

@router.post("/process", status_code=status.HTTP_200_OK)
async def process_clinical_audio(file: UploadFile = File(...)):
    """
    Ingests an incoming raw clinical audio recording file stream (.mp3, .wav, .m4a),
    caches it safely to the local disk, executes the automated medical transcription
    pipeline, and returns the verified structured text payload.
    """
    # 1. Validate file extension format boundary
    file_extension = os.path.splitext(file.filename)[1].lower()
    if file_extension not in [".wav", ".mp3", ".m4a", ".webm", ".ogg"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported audio file format: {file_extension}. Please submit a valid audio asset."
        )

    # 2. Establish local destination path inside the data folder
    os.makedirs(DATA_DIR, exist_ok=True)
    temp_file_path = DATA_DIR / file.filename
    
    try:
        # 3. Stream the uploaded binary stream directly to disk (shutil.copyfileobj)
        print(f"[API GATEWAY] Ingesting upload stream: {file.filename}")
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # 4. Hand off the cached file path straight to the pipeline execution thread
        transcribed_text = await audio_pipeline.transcribe_audio(str(temp_file_path))
        
        return {
            "file_name": file.filename,
            "format": file_extension,
            "transcription": transcribed_text
        }
        
    except Exception as e:
        print(f"[API ERROR] Core transaction processing collapsed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal service failure inside audio router processing boundary: {str(e)}"
        )
        
    finally:
        # 5. Safety Routine: Clean up the local disk cached file asset
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
            print("[API GATEWAY] Temporary cached disk file asset purged successfully.")