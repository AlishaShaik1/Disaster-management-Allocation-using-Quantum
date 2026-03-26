"""
Disaster Detection Engine
Uses ensemble of heuristic models and ML-inspired scoring to predict 
disaster probability and severity from weather, geographic, and environmental data.
"""

import numpy as np
import pandas as pd
import os
import joblib
from datetime import datetime
from typing import List, Dict, Tuple
from app.models.schemas import (
    DisasterPredictRequest, DisasterPrediction, DisasterPredictResponse,
    DisasterType, SeverityLevel, LocationData
)


class DisasterDetectionEngine:
    """
    Multi-hazard disaster detection engine that analyzes weather patterns,
    geographic features, and environmental indicators to predict disasters.
    """

    # Severity thresholds
    SEVERITY_THRESHOLDS = {
        SeverityLevel.LOW: (0, 2),
        SeverityLevel.MODERATE: (2, 4),
        SeverityLevel.HIGH: (4, 6),
        SeverityLevel.CRITICAL: (6, 8),
        SeverityLevel.CATASTROPHIC: (8, 10),
    }

    def __init__(self):
        self.model_version = "3.0.0-RealData"
        self.models = {
            'flood': None,
            'earthquake': None,
            'tsunami': None
        }
        self.models_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "models")
        self._load_ml_models()

    def _load_ml_models(self):
        """Attempt to load the localized real ML models."""
        for m_name in ['flood', 'earthquake', 'tsunami']:
            path = os.path.join(self.models_dir, f"{m_name}_model.pkl")
            if os.path.exists(path):
                try:
                    self.models[m_name] = joblib.load(path)
                    print(f"Loaded ML model: {m_name}")
                except Exception as e:
                    print(f"Error loading {m_name} model: {e}")
                    print(f"✅ Loaded {m_name} model from {path}")
                except Exception as e:
                    print(f"⚠️ Failed to load {m_name} model: {e}")

    def _get_severity_level(self, score: float) -> SeverityLevel:
        for level, (low, high) in self.SEVERITY_THRESHOLDS.items():
            if low <= score <= high:
                return level
        return SeverityLevel.CATASTROPHIC if score > 5 else SeverityLevel.LOW

    def _estimate_affected_area(self, severity: float, base_area: float = 50) -> float:
        return float(round(base_area * (severity / 5) ** 1.5, 2))

    def _estimate_affected_population(self, severity: float, population: int, area_ratio: float = 0.3) -> int:
        fraction = min(1.0, (severity / 10) * area_ratio * 2)
        return int(population * fraction)

    def _generate_recommendation(self, predictions: List[DisasterPrediction]) -> str:
        high_risk = [p for p in predictions if p.probability > 0.5]
        if not high_risk:
            return "Low overall risk. Maintain standard monitoring protocols."
        
        top = max(high_risk, key=lambda p: p.probability)
        severity_actions = {
            SeverityLevel.LOW: "Continue monitoring",
            SeverityLevel.MODERATE: "Issue advisory alerts to population",
            SeverityLevel.HIGH: "Activate emergency response teams and prepare evacuation",
            SeverityLevel.CRITICAL: "Immediate evacuation recommended. Deploy all available resources",
            SeverityLevel.CATASTROPHIC: "EMERGENCY: Full-scale disaster response required. Request mutual aid",
        }
        base = severity_actions.get(top.severity_level, "Monitor situation")
        return f"{base}. Primary threat: {top.disaster_type.value} (probability: {top.probability:.1%})"

    def _generate_explanation(self, predictions: List[DisasterPrediction], location: LocationData) -> str:
        high_risk = [p for p in predictions if p.probability > 0.3]
        if not high_risk:
            return (
                f"Analysis of {location.region_name} shows low risk across primary disaster categories. "
                "No immediate action required. Standard monitoring protocols should continue."
            )

        lines = [f"Multi-hazard real-data analysis for {location.region_name} at ({location.latitude}, {location.longitude}):"]
        for pred in sorted(high_risk, key=lambda p: -p.probability):
            lines.append(
                f"\n• {pred.disaster_type.value.upper()}: {pred.probability:.1%} probability, "
                f"severity {pred.severity_score:.1f}/10 ({pred.severity_level.value}). "
                f"Key factors: {', '.join(pred.risk_factors[:3])}"
            )
        
        top = max(high_risk, key=lambda p: p.severity_score)
        lines.append(
            f"\nPriority recommendation: Focus resources on {top.disaster_type.value} preparedness "
            f"for approximately {top.affected_population:,} people in {top.affected_area_km2:.0f} km² area."
        )
        return " ".join(lines)

    def _predict_with_ml(self, request: DisasterPredictRequest) -> List[DisasterPrediction]:
        """Use the trained scikit-learn models discretely on their valid features."""
        import pandas as pd
        predictions = []
        population = request.location.population or 100000
        
        # 1. Evaluate Flood Model
        if self.models['flood']:
            try:
                # Based on: ['Max_Temp', 'Relative_Humidity', 'Wind_Speed', 'Rainfall', 'ALT']
                f_df = pd.DataFrame([{
                    'Max_Temp': request.weather_data.temperature,
                    'Relative_Humidity': request.weather_data.humidity,
                    'Wind_Speed': request.weather_data.wind_speed,
                    'Rainfall': request.weather_data.precipitation,
                    'ALT': request.elevation or 0
                }])
                if self.models['flood'] is not None:
                    probs = self.models['flood'].predict_proba(f_df)[0]
                    flood_prob = float(probs[1]) if len(probs) > 1 else float(probs[0]) # Class 1 = Yes
                else:
                    flood_prob = 0.0
                
                if flood_prob > 0.05:
                    score = float(round(float(flood_prob) * 10, 2))
                    predictions.append(DisasterPrediction(
                        disaster_type=DisasterType.FLOOD,
                        probability=float(round(flood_prob, 4)),
                        severity_score=score,
                        severity_level=self._get_severity_level(score),
                        affected_area_km2=self._estimate_affected_area(score, request.location.area_km2 or 50),
                        affected_population=self._estimate_affected_population(score, population),
                        confidence=0.85,
                        risk_factors=[f"Rainfall: {request.weather_data.precipitation}mm", f"Humidity: {request.weather_data.humidity}%"],
                        timestamp=datetime.utcnow()
                    ))
            except Exception as e:
                print(f"Flood prediction err: {e}")
                
        # 2. Evaluate Earthquake Model
        if self.models['earthquake'] and request.seismic_activity is not None:
            try:
                # Based on: ['magnitude', 'depth'] (latitude/longitude missing in training dataset)
                e_df = pd.DataFrame([{
                    'magnitude': request.seismic_activity,
                    'depth': getattr(request, 'depth', 0) or 0
                }])
                
                if self.models['earthquake'] is not None:
                    probs = self.models['earthquake'].predict_proba(e_df)[0]
                    classes = self.models['earthquake'].classes_
                    highest_idx = int(np.argmax(probs))
                try:
                    le_path = os.path.join(self.models_dir, 'earthquake_label_encoder.pkl')
                    if os.path.exists(le_path):
                        le = joblib.load(le_path)
                        alert_type = le.inverse_transform([classes[highest_idx]])[0]
                    else:
                        alert_map_idx = {0: 'green', 1: 'orange', 2: 'red', 3: 'yellow'}
                        alert_type = alert_map_idx.get(classes[highest_idx], str(classes[highest_idx]))
                except:
                    alert_type = str(classes[highest_idx])

                alert_map = {'green': 0.1, 'yellow': 0.4, 'orange': 0.7, 'red': 0.95}
                eq_prob = float(alert_map.get(alert_type, 0.5))
                
                if eq_prob > 0.05:
                    score = float(round(eq_prob * 10, 2))
                    predictions.append(DisasterPrediction(
                        disaster_type=DisasterType.EARTHQUAKE,
                        probability=float(round(eq_prob, 4)),
                        severity_score=score,
                        severity_level=self._get_severity_level(score),
                        affected_area_km2=self._estimate_affected_area(score, request.location.area_km2 or 50),
                        affected_population=self._estimate_affected_population(score, population),
                        confidence=0.90,
                        risk_factors=[f"Seismic Magnitude: {request.seismic_activity}", f"Alert Level: {alert_type}"],
                        timestamp=datetime.utcnow()
                    ))
            except Exception as e:
                print(f"EQ prediction err: {e}")

        # 3. Evaluate Tsunami Model
        if self.models['tsunami'] and request.seismic_activity is not None:
            try:
                # Based on: ['magnitude', 'depth', 'latitude', 'longitude']
                t_df = pd.DataFrame([{
                    'magnitude': request.seismic_activity,
                    'depth': getattr(request, 'depth', 0) or 0,
                    'latitude': request.location.latitude,
                    'longitude': request.location.longitude
                }])
                if self.models['tsunami'] is not None:
                    probs = self.models['tsunami'].predict_proba(t_df)[0]
                    # Class 1 = Tsunami
                    tsunami_prob = float(probs[1]) if len(probs) > 1 else 0.0
                else:
                    tsunami_prob = 0.0
                
                if tsunami_prob > 0.05:
                    score = float(round(tsunami_prob * 10, 2))
                    predictions.append(DisasterPrediction(
                        disaster_type=DisasterType.TSUNAMI,
                        probability=float(round(tsunami_prob, 4)),
                        severity_score=score,
                        severity_level=self._get_severity_level(score),
                        affected_area_km2=self._estimate_affected_area(score, request.location.area_km2 or 50),
                        affected_population=self._estimate_affected_population(score, population),
                        confidence=0.88,
                        risk_factors=[f"Triggering Magnitude: {request.seismic_activity}"],
                        timestamp=datetime.utcnow()
                    ))
            except Exception as e:
                print(f"Tsunami prediction err: {e}")

        return predictions

    def predict(self, request: DisasterPredictRequest) -> DisasterPredictResponse:
        """Run disaster prediction pipeline using the isolated dataset models."""
        predictions = self._predict_with_ml(request)

        # Sort by probability descending
        predictions.sort(key=lambda p: -p.probability)

        # Overall risk score
        if predictions:
            overall_risk = min(100, max(p.probability * 100 * (1 + p.severity_score / 20) for p in predictions))
        else:
            overall_risk = 0.0

        return DisasterPredictResponse(
            location=request.location,
            predictions=predictions,
            overall_risk_score=float(round(float(overall_risk), 2)),
            recommendation=self._generate_recommendation(predictions),
            ai_explanation=self._generate_explanation(predictions, request.location),
        )


# Singleton instance
disaster_engine = DisasterDetectionEngine()
