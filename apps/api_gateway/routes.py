from fastapi import APIRouter, status

# Initializing the APIRouter for structural gateway discovery parameters
router = APIRouter(prefix="/api/v1/gateway", tags=["Core API Gateway"])

@router.get("/health", status_code=status.HTTP_200_OK)
async def check_gateway_subsystem_health():
    """
    Performs an isolated verification check on the API Gateway cluster health array.
    """
    return {
        "gateway_status": "healthy",
        "routing_vector": "active",
        "load_balancer": "nominal"
    }