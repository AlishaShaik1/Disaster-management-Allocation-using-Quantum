"""
Resource Allocation API Router (Quantum Optimization)
"""

from fastapi import APIRouter, HTTPException
from app.models.schemas import AllocationRequest, AllocationResponse
from app.engines.quantum_optimization import quantum_engine

router = APIRouter(prefix="/api/resources", tags=["Resource Allocation"])


@router.post("/allocate", response_model=AllocationResponse)
async def allocate_resources(request: AllocationRequest):
    """
    Compute optimal resource allocation using quantum optimization.
    
    Uses QUBO formulation and QAOA algorithm to find the optimal
    distribution of rescue resources across disaster zones.
    
    Supports three methods:
    - qaoa: Quantum approximate optimization
    - classical: Greedy classical solver
    - hybrid: Best of both (default recommended)
    """
    try:
        result = quantum_engine.optimize(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Optimization failed: {str(e)}")
