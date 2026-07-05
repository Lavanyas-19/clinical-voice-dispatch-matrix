from fastapi import APIRouter, status, HTTPException
from typing import Dict, Any
from apps.reasoning_engine.classifier import RandomForestTriageModel

# Initialize the router for our analytical reasoning microservice layer
router = APIRouter(prefix="/api/v1/reasoning", tags=["Reasoning Engine Classifier"])

# Instantiate our core machine learning model engine instance
ml_model = RandomForestTriageModel()

@router.post("/predict", status_code=status.HTTP_200_OK)
def evaluate_features_vector(payload: Dict[str, Any]):
    """
    Ingests structural numerical metric dictionaries, maps vector properties,
    and returns analytical risk assessments.
    """
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Payload cannot map empty dictionary structures."
        )
        
    try:
        # Evaluate feature profiles against our triage classifier algorithms
        analysis_result = ml_model.predict_triage_tier(payload)
        return analysis_result
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal systemic failure inside Reasoning microservice routing layer boundary: {str(e)}"
        )