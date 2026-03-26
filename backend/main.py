"""
Quantum Disaster Resource Allocation AI - Main Application

A research-level AI platform that predicts disaster severity, estimates
resource demand, and optimally distributes rescue resources using
hybrid AI + quantum optimization.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import disaster, demand, resources, simulation

app = FastAPI(
    title="Quantum Disaster Resource Allocation AI",
    description=(
        "AI-powered disaster intelligence platform combining deep learning "
        "disaster prediction, demand forecasting, and quantum optimization "
        "for optimal rescue resource allocation."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(disaster.router)
app.include_router(demand.router)
app.include_router(resources.router)
app.include_router(simulation.router)


@app.get("/")
async def root():
    return {
        "name": "Quantum Disaster Resource Allocation AI",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "disaster_prediction": "/api/disaster/predict",
            "demand_forecast": "/api/demand/forecast",
            "resource_allocation": "/api/resources/allocate",
            "simulation": "/api/simulation/run",
            "dashboard": "/api/dashboard/overview",
            "analytics": "/api/analytics/data",
            "docs": "/docs",
        },
    }


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "quantum-disaster-ai"}
