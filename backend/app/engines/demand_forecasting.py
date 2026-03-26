"""
Demand Forecasting Engine
Predicts resource demand for disaster-affected regions using
statistical models and heuristic-based forecasting.
"""

import numpy as np
from app.models.schemas import (
    DemandForecastRequest, DemandForecastResponse, ResourceDemand,
    DisasterType
)


class DemandForecastingEngine:
    """
    Forecasts resource needs per disaster zone based on disaster type,
    severity, population, and infrastructure damage.
    """

    # Base demand per 1000 affected people for each disaster type
    BASE_DEMAND_PER_1K = {
        DisasterType.FLOOD: {
            "food_packets": 500, "water_liters": 3000, "medical_teams": 2,
            "rescue_teams": 3, "ambulances": 2, "temporary_shelters": 100,
            "blankets": 300, "first_aid_kits": 150,
        },
        DisasterType.EARTHQUAKE: {
            "food_packets": 600, "water_liters": 3500, "medical_teams": 4,
            "rescue_teams": 5, "ambulances": 4, "temporary_shelters": 200,
            "blankets": 400, "first_aid_kits": 250,
        },
        DisasterType.CYCLONE: {
            "food_packets": 450, "water_liters": 2500, "medical_teams": 2,
            "rescue_teams": 2, "ambulances": 2, "temporary_shelters": 150,
            "blankets": 350, "first_aid_kits": 120,
        },
        DisasterType.WILDFIRE: {
            "food_packets": 300, "water_liters": 2000, "medical_teams": 3,
            "rescue_teams": 4, "ambulances": 3, "temporary_shelters": 80,
            "blankets": 200, "first_aid_kits": 180,
        },
        DisasterType.TSUNAMI: {
            "food_packets": 700, "water_liters": 4000, "medical_teams": 5,
            "rescue_teams": 6, "ambulances": 5, "temporary_shelters": 250,
            "blankets": 500, "first_aid_kits": 300,
        },
        DisasterType.LANDSLIDE: {
            "food_packets": 400, "water_liters": 2200, "medical_teams": 3,
            "rescue_teams": 4, "ambulances": 3, "temporary_shelters": 120,
            "blankets": 250, "first_aid_kits": 160,
        },
    }

    # Severity multiplier curve
    SEVERITY_MULTIPLIERS = {
        (0, 2): 0.5,
        (2, 4): 0.8,
        (4, 6): 1.2,
        (6, 8): 1.8,
        (8, 10): 2.5,
    }

    def __init__(self):
        self.model_version = "1.0.0"
        np.random.seed(42)

    def _get_severity_multiplier(self, severity: float) -> float:
        """Get demand multiplier based on severity score."""
        for (low, high), mult in self.SEVERITY_MULTIPLIERS.items():
            if low <= severity < high:
                return mult
        return 2.5

    def _apply_duration_factor(self, base: float, duration_hours: int) -> float:
        """Scale demand based on duration (longer = more resources needed)."""
        # Logarithmic scaling - first 24h is critical, then diminishing returns
        if duration_hours <= 24:
            return base * 1.0
        elif duration_hours <= 48:
            return base * 1.4
        elif duration_hours <= 72:
            return base * 1.7
        else:
            return base * (1.7 + np.log2(duration_hours / 72) * 0.3)

    def _apply_infrastructure_factor(self, base: float, damage: float) -> float:
        """More infrastructure damage = more resources needed."""
        return base * (1 + damage * 0.8)

    def _apply_accessibility_factor(self, base: float, accessibility: float) -> float:
        """Lower accessibility may mean fewer resources can be delivered but more are needed."""
        return base * (1 + (1 - accessibility) * 0.4)

    def forecast(self, request: DemandForecastRequest) -> DemandForecastResponse:
        """Run demand forecasting pipeline."""
        base_demand = self.BASE_DEMAND_PER_1K.get(
            request.disaster_type,
            self.BASE_DEMAND_PER_1K[DisasterType.FLOOD]
        )

        population_factor = request.affected_population / 1000.0
        severity_mult = self._get_severity_multiplier(request.severity_score)

        demand_values = {}
        for resource, base_per_1k in base_demand.items():
            value = base_per_1k * population_factor * severity_mult
            value = self._apply_duration_factor(value, request.duration_hours)
            value = self._apply_infrastructure_factor(value, request.infrastructure_damage)
            value = self._apply_accessibility_factor(value, request.accessibility_score)
            # Add small random variation (±5%)
            value *= np.random.uniform(0.95, 1.05)
            demand_values[resource] = max(1, int(round(value)))

        demand = ResourceDemand(**demand_values)

        # Urgency score based on severity and time criticality
        urgency = min(100, request.severity_score * 10 + (1 - request.accessibility_score) * 20)
        time_critical = request.severity_score >= 7 or urgency >= 80

        # Forecast confidence decreases with higher severity (more uncertainty)
        confidence = max(0.5, 0.95 - request.severity_score * 0.04)
        confidence += np.random.uniform(-0.03, 0.03)
        confidence = np.clip(confidence, 0.4, 0.98)

        explanation = self._generate_explanation(request, demand, urgency, time_critical)

        return DemandForecastResponse(
            region_name=request.region_name,
            disaster_type=request.disaster_type,
            demand=demand,
            urgency_score=round(urgency, 2),
            time_critical=time_critical,
            forecast_confidence=round(float(confidence), 4),
            ai_explanation=explanation,
        )

    def _generate_explanation(
        self, request: DemandForecastRequest, demand: ResourceDemand,
        urgency: float, time_critical: bool
    ) -> str:
        """Generate AI explanation for the forecast."""
        parts = [
            f"Demand forecast for {request.region_name} ({request.disaster_type.value}, "
            f"severity {request.severity_score}/10):",
            f"\nAffected population: {request.affected_population:,}. "
            f"Infrastructure damage: {request.infrastructure_damage:.0%}. "
            f"Accessibility: {request.accessibility_score:.0%}.",
            f"\nProjected needs over {request.duration_hours}h: "
            f"{demand.food_packets:,} food packets, {demand.water_liters:,}L water, "
            f"{demand.medical_teams} medical teams, {demand.rescue_teams} rescue teams.",
        ]

        if time_critical:
            parts.append(
                "\n⚠️ TIME-CRITICAL: Immediate deployment recommended. "
                "Delayed response significantly increases casualty risk."
            )

        if request.infrastructure_damage > 0.7:
            parts.append(
                "\nSevere infrastructure damage may impede ground transport. "
                "Recommend aerial delivery and helicopter deployment."
            )

        if request.accessibility_score < 0.3:
            parts.append(
                "\nLow accessibility score indicates difficult terrain or blocked routes. "
                "Consider alternative supply chain routes and drone-based delivery."
            )

        return " ".join(parts)


# Singleton instance
demand_engine = DemandForecastingEngine()
