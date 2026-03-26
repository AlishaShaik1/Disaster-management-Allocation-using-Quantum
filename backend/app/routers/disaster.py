"""
Disaster Detection API Router
"""

from fastapi import APIRouter, HTTPException
from app.models.schemas import DisasterPredictRequest, DisasterPredictResponse
from app.engines.disaster_detection import disaster_engine

router = APIRouter(prefix="/api/disaster", tags=["Disaster Detection"])


@router.post("/predict", response_model=DisasterPredictResponse)
async def predict_disaster(request: DisasterPredictRequest):
    """
    Predict disaster probability and severity for a given location.
    
    Analyzes weather data, geographic features, and environmental indicators
    to produce multi-hazard risk assessment.
    """
    try:
        result = disaster_engine.predict(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")
