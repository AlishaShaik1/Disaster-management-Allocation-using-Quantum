"""
Simulation & Dashboard API Router
"""

from fastapi import APIRouter, HTTPException
from app.models.schemas import SimulationConfig, SimulationResult
from app.engines.simulation import simulation_engine
from app.engines.sample_data import sample_data

router = APIRouter(tags=["Simulation & Dashboard"])


@router.post("/api/simulation/run", response_model=SimulationResult)
async def run_simulation(config: SimulationConfig):
    """
    Run a disaster simulation with configurable parameters.
    
    Simulates a disaster scenario, generates affected zones,
    runs quantum optimization for resource allocation,
    and produces evacuation recommendations.
    """
    try:
        result = simulation_engine.run_simulation(config)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Simulation failed: {str(e)}")

from app.engines.eonet_service import eonet_service

@router.get("/api/dashboard/overview")
async def get_dashboard_overview():
    """
    Get dashboard overview with active disasters from NASA EONET,
    plus resource utilization and recent predictions.
    """
    try:
        data = sample_data.get_dashboard_overview()
        
        # Override mock zones with real NASA EONET events
        live_events = await eonet_service.get_active_events()
        if live_events:
            data["zones"] = live_events
            data["active_disasters"] = len(live_events)
            data["total_affected_population"] = sum(z["affected_population"] for z in live_events)
            data["resources_deployed"] = sum(z["resources_deployed"] for z in live_events)
            
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Dashboard data failed: {str(e)}")

@router.get("/api/analytics/data")
async def get_analytics_data():
    """
    Get analytics data including response times, resource usage,
    prediction accuracy, and efficiency metrics.
    """
    try:
        return sample_data.get_analytics_data()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analytics data failed: {str(e)}")
