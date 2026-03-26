"""
Sample data provider for the dashboard and analytics pages.
Generates realistic demo data for visualization.
"""

import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List


class SampleDataProvider:
    """Provides realistic sample data for dashboard and analytics."""

    def __init__(self):
        np.random.seed(42)

    def get_dashboard_overview(self) -> Dict:
        """Generate dashboard overview data."""
        zones = [
            {
                "zone_id": "zone_001",
                "zone_name": "Mumbai Coastal",
                "latitude": 19.0760,
                "longitude": 72.8777,
                "disaster_type": "flood",
                "severity_score": 7.8,
                "severity_level": "critical",
                "affected_population": 145000,
                "status": "active",
                "resources_deployed": 42,
            },
            {
                "zone_id": "zone_002",
                "zone_name": "Chennai Delta",
                "latitude": 13.0827,
                "longitude": 80.2707,
                "disaster_type": "cyclone",
                "severity_score": 6.2,
                "severity_level": "high",
                "affected_population": 89000,
                "status": "active",
                "resources_deployed": 28,
            },
            {
                "zone_id": "zone_003",
                "zone_name": "Uttarakhand Hills",
                "latitude": 30.0668,
                "longitude": 79.0193,
                "disaster_type": "landslide",
                "severity_score": 5.5,
                "severity_level": "high",
                "affected_population": 34000,
                "status": "monitoring",
                "resources_deployed": 15,
            },
            {
                "zone_id": "zone_004",
                "zone_name": "Gujarat Kutch",
                "latitude": 23.2156,
                "longitude": 69.6669,
                "disaster_type": "earthquake",
                "severity_score": 8.3,
                "severity_level": "critical",
                "affected_population": 210000,
                "status": "active",
                "resources_deployed": 58,
            },
            {
                "zone_id": "zone_005",
                "zone_name": "Rajasthan Arid",
                "latitude": 26.9124,
                "longitude": 75.7873,
                "disaster_type": "wildfire",
                "severity_score": 4.1,
                "severity_level": "moderate",
                "affected_population": 22000,
                "status": "monitoring",
                "resources_deployed": 8,
            },
            {
                "zone_id": "zone_006",
                "zone_name": "Andaman Coast",
                "latitude": 11.7401,
                "longitude": 92.6586,
                "disaster_type": "tsunami",
                "severity_score": 3.8,
                "severity_level": "moderate",
                "affected_population": 15000,
                "status": "warning",
                "resources_deployed": 5,
            },
            {
                "zone_id": "zone_007",
                "zone_name": "Kerala Backwaters",
                "latitude": 9.9312,
                "longitude": 76.2673,
                "disaster_type": "flood",
                "severity_score": 6.9,
                "severity_level": "high",
                "affected_population": 78000,
                "status": "active",
                "resources_deployed": 32,
            },
            {
                "zone_id": "zone_008",
                "zone_name": "Assam Brahmaputra",
                "latitude": 26.2006,
                "longitude": 92.9376,
                "disaster_type": "flood",
                "severity_score": 7.2,
                "severity_level": "critical",
                "affected_population": 125000,
                "status": "active",
                "resources_deployed": 38,
            },
        ]

        active_count = sum(1 for z in zones if z["status"] == "active")
        total_affected = sum(z["affected_population"] for z in zones)
        total_deployed = sum(z["resources_deployed"] for z in zones)

        recent_predictions = [
            {
                "id": "pred_001",
                "region": "Mumbai Coastal",
                "disaster_type": "flood",
                "probability": 0.82,
                "severity": 7.8,
                "timestamp": (datetime.utcnow() - timedelta(hours=2)).isoformat(),
            },
            {
                "id": "pred_002",
                "region": "Gujarat Kutch",
                "disaster_type": "earthquake",
                "probability": 0.74,
                "severity": 8.3,
                "timestamp": (datetime.utcnow() - timedelta(hours=5)).isoformat(),
            },
            {
                "id": "pred_003",
                "region": "Chennai Delta",
                "disaster_type": "cyclone",
                "probability": 0.68,
                "severity": 6.2,
                "timestamp": (datetime.utcnow() - timedelta(hours=8)).isoformat(),
            },
            {
                "id": "pred_004",
                "region": "Assam Brahmaputra",
                "disaster_type": "flood",
                "probability": 0.71,
                "severity": 7.2,
                "timestamp": (datetime.utcnow() - timedelta(hours=12)).isoformat(),
            },
        ]

        return {
            "active_disasters": active_count,
            "total_affected_population": total_affected,
            "resources_deployed": total_deployed,
            "optimization_score": 87.3,
            "response_efficiency": 82.6,
            "zones": zones,
            "recent_predictions": recent_predictions,
            "resource_utilization": {
                "rescue_teams": 0.78,
                "medical_teams": 0.85,
                "helicopters": 0.60,
                "food_trucks": 0.92,
                "ambulances": 0.73,
                "boats": 0.45,
                "drones": 0.55,
            },
        }

    def get_analytics_data(self) -> Dict:
        """Generate analytics data."""
        # Response times over last 30 days
        response_times = []
        for i in range(30):
            date = (datetime.utcnow() - timedelta(days=29 - i)).strftime("%Y-%m-%d")
            response_times.append({
                "date": date,
                "avg_response_minutes": round(30 + np.random.normal(0, 8), 1),
                "target_minutes": 45,
            })

        # Resource usage breakdown
        resource_usage = [
            {"resource": "Rescue Teams", "used": 78, "total": 100, "efficiency": 92},
            {"resource": "Medical Teams", "used": 68, "total": 80, "efficiency": 88},
            {"resource": "Helicopters", "used": 30, "total": 50, "efficiency": 85},
            {"resource": "Food Trucks", "used": 276, "total": 300, "efficiency": 95},
            {"resource": "Ambulances", "used": 110, "total": 150, "efficiency": 90},
            {"resource": "Boats", "used": 45, "total": 100, "efficiency": 78},
            {"resource": "Drones", "used": 110, "total": 200, "efficiency": 82},
        ]

        # Prediction accuracy over time
        prediction_accuracy = []
        for i in range(12):
            month = (datetime.utcnow() - timedelta(days=30 * (11 - i))).strftime("%Y-%m")
            prediction_accuracy.append({
                "month": month,
                "accuracy": round(70 + i * 2 + np.random.normal(0, 2), 1),
                "model_version": f"v1.{i}",
            })

        # Coverage history
        coverage_history = []
        for i in range(30):
            date = (datetime.utcnow() - timedelta(days=29 - i)).strftime("%Y-%m-%d")
            coverage_history.append({
                "date": date,
                "coverage_percent": round(75 + np.random.normal(0, 5), 1),
                "target_percent": 90,
            })

        # Disaster frequency by type
        disaster_frequency = [
            {"type": "Flood", "count": 42, "trend": "increasing", "color": "#3b82f6"},
            {"type": "Earthquake", "count": 18, "trend": "stable", "color": "#f59e0b"},
            {"type": "Cyclone", "count": 24, "trend": "increasing", "color": "#8b5cf6"},
            {"type": "Wildfire", "count": 31, "trend": "increasing", "color": "#ef4444"},
            {"type": "Tsunami", "count": 5, "trend": "stable", "color": "#06b6d4"},
            {"type": "Landslide", "count": 15, "trend": "decreasing", "color": "#84cc16"},
        ]

        efficiency_metrics = {
            "avg_response_time_min": 34.2,
            "resource_utilization_pct": 82.6,
            "prediction_accuracy_pct": 89.3,
            "coverage_pct": 87.1,
            "quantum_optimization_improvement_pct": 23.7,
            "lives_assisted": 718000,
            "total_deployments": 226,
            "avg_coverage_score": 85.4,
        }

        return {
            "response_times": response_times,
            "resource_usage": resource_usage,
            "prediction_accuracy": prediction_accuracy,
            "coverage_history": coverage_history,
            "disaster_frequency": disaster_frequency,
            "efficiency_metrics": efficiency_metrics,
        }


# Singleton
sample_data = SampleDataProvider()
