from fastapi import APIRouter, HTTPException, status, Body
from apps.clinical_nlp.pipeline import ClinicalNLPExtractionEngine

# Initialize the router for our standalone NLP extraction module layer
router = APIRouter(prefix="/api/v1/nlp", tags=["Clinical NLP Extraction"])

# Instantiate our core NLP entity parser engine instance
nlp_engine = ClinicalNLPExtractionEngine()

@router.post("/extract", status_code=status.HTTP_200_OK)
async def extract_clinical_parameters_from_text(transcript: str = Body(..., embed=True)):
    """
    Ingests an explicit raw text string transcript, parses the data content arrays,
    and returns structured demographic and symptomatic metrics frames.
    """
    if not transcript.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incoming text stream transcript field cannot map empty strings."
        )
        
    try:
        # Pass the raw text payload to our entity extraction engines
        extracted_payload = await nlp_engine.extract_clinical_entities(transcript)
        return extracted_payload
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal systemic failure inside NLP microservice routing layer boundary: {str(e)}"
        )