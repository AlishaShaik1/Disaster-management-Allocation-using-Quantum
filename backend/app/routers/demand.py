"""
Demand Forecasting API Router
"""

from fastapi import APIRouter, HTTPException
from app.models.schemas import DemandForecastRequest, DemandForecastResponse
from app.engines.demand_forecasting import demand_engine

router = APIRouter(prefix="/api/demand", tags=["Demand Forecasting"])


@router.post("/forecast", response_model=DemandForecastResponse)
async def forecast_demand(request: DemandForecastRequest):
    """
    Forecast resource demand for a disaster-affected region.
    
    Predicts food, water, medical, rescue, and shelter needs based on
    disaster type, severity, population, and infrastructure status.
    """
    try:
        result = demand_engine.forecast(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Forecast failed: {str(e)}")
