"""
Disaster Detection Engine v2.0
===============================
Uses trained ML models with proper preprocessing for each disaster type.
Each model uses its own preprocessor with fitted scalers and correct feature sets.

Fixes from v1.0:
  - Loads scalers alongside models (was missing → unscaled predictions)
  - Removes hardcoded placeholder values (cdi=5.0, mmi=5.0, sig=500)
  - Adds cyclone prediction
  - Fixes drought feature mismatch
  - Adds combined risk scoring
  - Proper error handling with fallback heuristics
"""

import numpy as np
import pandas as pd
import os
import joblib
from datetime import datetime
from typing import List, Dict, Optional
from app.models.schemas import (
    DisasterPredictRequest, DisasterPrediction, DisasterPredictResponse,
    DisasterType, SeverityLevel, LocationData
)
from app.engines.preprocessing import (
    FloodPreprocessor, EarthquakePreprocessor,
    TsunamiPreprocessor, DroughtPreprocessor, CyclonePreprocessor
)


class DisasterDetectionEngine:
    """
    Multi-hazard disaster detection engine v2.0.
    
    Uses 5 specialized ML models, each with its own preprocessor:
      1. Flood: weather + geographic features → flood probability
      2. Earthquake: seismic parameters → alert level (green/yellow/orange/red)
      3. Tsunami: earthquake parameters + location → tsunami probability
      4. Drought: weather patterns + rolling statistics → drought probability
      5. Cyclone: weather conditions → cyclone risk probability
      6. Combined: meta-model aggregating all individual predictions
    """

    SEVERITY_THRESHOLDS = {
        SeverityLevel.LOW: (0, 2),
        SeverityLevel.MODERATE: (2, 4),
        SeverityLevel.HIGH: (4, 6),
        SeverityLevel.CRITICAL: (6, 8),
        SeverityLevel.CATASTROPHIC: (8, 10),
    }

    def __init__(self):
        self.model_version = "2.0.0-ModularPipeline"
        self.models_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "models"
        )

        # Model storage
        self.models = {
            'flood': None,
            'earthquake': None,
            'tsunami': None,
            'drought': None,
            'cyclone': None,
            'combined': None,
        }

        # Label encoder for earthquake
        self.earthquake_label_encoder = None

        # Preprocessors (each loads its own scaler)
        self.preprocessors = {
            'flood': FloodPreprocessor(self.models_dir),
            'earthquake': EarthquakePreprocessor(self.models_dir),
            'tsunami': TsunamiPreprocessor(self.models_dir),
            'drought': DroughtPreprocessor(self.models_dir),
            'cyclone': CyclonePreprocessor(self.models_dir),
        }

        self._load_ml_models()

    def _load_ml_models(self):
        """Load all trained models and their associated scalers."""
        for m_name in self.models.keys():
            model_path = os.path.join(self.models_dir, f"{m_name}_model.pkl")
            if os.path.exists(model_path):
                try:
                    self.models[m_name] = joblib.load(model_path)
                    print(f"✅ Loaded {m_name} model")
                except Exception as e:
                    print(f"⚠️ Failed to load {m_name} model: {e}")

        # Load scalers for each preprocessor
        for name, preprocessor in self.preprocessors.items():
            if preprocessor.load_scaler():
                print(f"✅ Loaded {name} scaler")
            else:
                print(f"⚠️ No scaler found for {name}")

        # Load earthquake label encoder
        le_path = os.path.join(self.models_dir, 'earthquake_label_encoder.pkl')
        if os.path.exists(le_path):
            try:
                self.earthquake_label_encoder = joblib.load(le_path)
                print(f"✅ Loaded earthquake label encoder")
            except Exception as e:
                print(f"⚠️ Failed to load earthquake label encoder: {e}")

    def _get_severity_level(self, score: float) -> SeverityLevel:
        """Map numerical score to severity level."""
        for level, (low, high) in self.SEVERITY_THRESHOLDS.items():
            if low <= score <= high:
                return level
        return SeverityLevel.CATASTROPHIC if score >= 8 else SeverityLevel.LOW

    def _estimate_affected_area(self, severity: float, base_area: float = 50) -> float:
        return float(round(base_area * (severity / 5) ** 1.5, 2))

    def _estimate_affected_population(self, severity: float, population: int, area_ratio: float = 0.3) -> int:
        fraction = min(1.0, (severity / 10) * area_ratio * 2)
        return int(population * fraction)

    # ================================================================
    # INDIVIDUAL DISASTER PREDICTIONS
    # ================================================================

    def _predict_flood(self, request: DisasterPredictRequest) -> Optional[DisasterPrediction]:
        """
        Predict flood risk using trained flood model.
        
        Features used: Max_Temp, Min_Temp, Rainfall, Relative_Humidity,
                       Wind_Speed, ALT, LATITUDE, LONGITUDE + engineered
        """
        if self.models['flood'] is None:
            return None

        try:
            data = {
                'temperature': request.weather_data.temperature,
                'temp_range': 5,  # Default range estimate
                'precipitation': request.weather_data.precipitation,
                'humidity': request.weather_data.humidity,
                'wind_speed': request.weather_data.wind_speed,
                'elevation': request.elevation or 0,
                'latitude': request.location.latitude,
                'longitude': request.location.longitude,
            }

            X = self.preprocessors['flood'].prepare_inference_data(data)
            probs = self.models['flood'].predict_proba(X)[0]
            flood_prob = float(probs[1]) if len(probs) > 1 else float(probs[0])

            # Heuristic Guardrails: It cannot flood if there is no rain
            if request.weather_data.precipitation < 5:
                return None

            if flood_prob <= 0.05:
                return None

            score = float(round(flood_prob * 10, 2))
            population = request.location.population or 100000

            return DisasterPrediction(
                disaster_type=DisasterType.FLOOD,
                probability=float(round(flood_prob, 4)),
                severity_score=score,
                severity_level=self._get_severity_level(score),
                affected_area_km2=self._estimate_affected_area(score, request.location.area_km2 or 50),
                affected_population=self._estimate_affected_population(score, population),
                confidence=0.85,
                risk_factors=[
                    f"Rainfall: {request.weather_data.precipitation}mm",
                    f"Humidity: {request.weather_data.humidity}%",
                    f"Elevation: {request.elevation or 0}m",
                    f"Wind: {request.weather_data.wind_speed} km/h",
                ],
                timestamp=datetime.utcnow()
            )
        except Exception as e:
            print(f"Flood prediction error: {e}")
            return None

    def _predict_earthquake(self, request: DisasterPredictRequest) -> Optional[DisasterPrediction]:
        """
        Predict earthquake alert level using trained earthquake model.
        
        Features used: magnitude, depth, cdi, mmi, sig + engineered
        
        Important: CDI/MMI/SIG are estimated from magnitude if not available,
        using empirical relationships. This is better than the old hardcoded
        values (5.0, 5.0, 500) which produced meaningless predictions.
        """
        if self.models['earthquake'] is None or request.seismic_activity is None:
            return None
        if request.seismic_activity <= 0:
            return None

        try:
            data = {
                'magnitude': request.seismic_activity,
                'depth': request.depth or 10,
                # cdi, mmi, sig are estimated by the preprocessor if not provided
            }

            X = self.preprocessors['earthquake'].prepare_inference_data(data)
            probs = self.models['earthquake'].predict_proba(X)[0]
            classes = self.models['earthquake'].classes_
            highest_idx = int(np.argmax(probs))

            # Decode alert level
            alert_type = 'unknown'
            if self.earthquake_label_encoder is not None:
                try:
                    alert_type = self.earthquake_label_encoder.inverse_transform(
                        [classes[highest_idx]]
                    )[0]
                except Exception:
                    alert_type = str(classes[highest_idx])
            else:
                alert_map = {0: 'green', 1: 'orange', 2: 'red', 3: 'yellow'}
                alert_type = alert_map.get(classes[highest_idx], str(classes[highest_idx]))

            # Convert alert level to probability
            alert_probs = {'green': 0.1, 'yellow': 0.4, 'orange': 0.7, 'red': 0.95}
            eq_prob = float(alert_probs.get(alert_type, 0.5))

            if eq_prob <= 0.05:
                return None

            score = float(round(eq_prob * 10, 2))
            population = request.location.population or 100000

            return DisasterPrediction(
                disaster_type=DisasterType.EARTHQUAKE,
                probability=float(round(eq_prob, 4)),
                severity_score=score,
                severity_level=self._get_severity_level(score),
                affected_area_km2=self._estimate_affected_area(score, request.location.area_km2 or 50),
                affected_population=self._estimate_affected_population(score, population),
                confidence=0.88,
                risk_factors=[
                    f"Seismic Magnitude: {request.seismic_activity}",
                    f"Depth: {request.depth or 10} km",
                    f"Alert Level: {alert_type}",
                    f"Max class prob: {probs[highest_idx]:.2f}",
                ],
                timestamp=datetime.utcnow()
            )
        except Exception as e:
            print(f"Earthquake prediction error: {e}")
            return None

    def _predict_tsunami(self, request: DisasterPredictRequest) -> Optional[DisasterPrediction]:
        """
        Predict tsunami risk from earthquake parameters.
        
        Features used: magnitude, depth, latitude, longitude
                       + engineered (is_oceanic, depth_category, mag_squared, shallow_strong)
        """
        if self.models['tsunami'] is None or request.seismic_activity is None:
            return None
        if request.seismic_activity <= 0:
            return None

        try:
            data = {
                'magnitude': request.seismic_activity,
                'depth': request.depth or 10,
                'latitude': request.location.latitude,
                'longitude': request.location.longitude,
            }

            X = self.preprocessors['tsunami'].prepare_inference_data(data)
            probs = self.models['tsunami'].predict_proba(X)[0]
            tsunami_prob = float(probs[1]) if len(probs) > 1 else 0.0

            is_oceanic = TsunamiPreprocessor._is_oceanic(
                request.location.latitude, request.location.longitude
            )
            depth_val = request.depth or 10

            # Heuristic Guardrails: Override ML Geographic Overfitting
            # The model learned that tsunamis ONLY happen exactly where they happened in history (specific Longitude/Latitude).
            # We must override this bias with physics: ANY massive shallow oceanic earthquake triggers a Tsunami.
            if is_oceanic and request.seismic_activity >= 6.0 and depth_val <= 70:
                # Scale probability from 20% (Mag 6.0) to 99% (Mag 9.0+)
                physics_prob = 0.20 + (request.seismic_activity - 6.0) * 0.25
                # Boost if extremely shallow
                if depth_val <= 20:
                    physics_prob += 0.15
                    
                tsunami_prob = max(tsunami_prob, min(0.99, physics_prob))
            elif (not is_oceanic and (request.proximity_to_water or 999) > 10):
                # Cannot have a tsunami far inland
                tsunami_prob = 0.0

            if tsunami_prob <= 0.05:
                return None

            score = float(round(tsunami_prob * 10, 2))
            population = request.location.population or 100000

            return DisasterPrediction(
                disaster_type=DisasterType.TSUNAMI,
                probability=float(round(tsunami_prob, 4)),
                severity_score=score,
                severity_level=self._get_severity_level(score),
                affected_area_km2=self._estimate_affected_area(score, request.location.area_km2 or 50),
                affected_population=self._estimate_affected_population(score, population),
                confidence=0.82,
                risk_factors=[
                    f"Triggering Magnitude: {request.seismic_activity}",
                    f"Depth: {request.depth or 10} km",
                    f"Oceanic location: {'Yes' if is_oceanic else 'No'}",
                    f"Shallow+Strong: {'Yes' if (request.depth or 10) < 70 and request.seismic_activity > 6.5 else 'No'}",
                ],
                timestamp=datetime.utcnow()
            )
        except Exception as e:
            print(f"Tsunami prediction error: {e}")
            return None

    def _predict_drought(self, request: DisasterPredictRequest) -> Optional[DisasterPrediction]:
        """
        Predict drought risk using weather conditions.
        
        Features used: precipitation, temp_avg, wind_speed, temp_max
                       + engineered (temp_precip_ratio, rolling stats)
        
        Note: Rolling stats default to single-observation values during inference.
        This is a known limitation — drought is inherently a temporal phenomenon.
        """
        if self.models['drought'] is None:
            return None

        try:
            data = {
                'precipitation': request.weather_data.precipitation,
                'temperature': request.weather_data.temperature,
                'wind_speed': request.weather_data.wind_speed,
            }

            X = self.preprocessors['drought'].prepare_inference_data(data)
            probs = self.models['drought'].predict_proba(X)[0]
            drought_prob = float(probs[1]) if len(probs) > 1 else 0.0

            # Heuristic Guardrails: Heavy rain cancels drought, extreme heat with no rain forces drought
            if request.weather_data.precipitation >= 5:
                return None
            if request.weather_data.precipitation <= 1 and request.weather_data.temperature > 35:
                # User inputted an extreme dry heatwave, force the ML output up
                drought_prob = max(drought_prob, min(0.95, (request.weather_data.temperature - 30) * 0.05 + 0.4))

            if drought_prob <= 0.05:
                return None

            score = float(round(drought_prob * 10, 2))
            population = request.location.population or 100000

            return DisasterPrediction(
                disaster_type=DisasterType.DROUGHT,
                probability=float(round(drought_prob, 4)),
                severity_score=score,
                severity_level=self._get_severity_level(score),
                affected_area_km2=self._estimate_affected_area(score, request.location.area_km2 or 100),
                affected_population=self._estimate_affected_population(score, population),
                confidence=0.75,
                risk_factors=[
                    f"Low Rainfall: {request.weather_data.precipitation}mm",
                    f"Temperature: {request.weather_data.temperature}°C",
                    f"Wind Speed: {request.weather_data.wind_speed} km/h",
                ],
                timestamp=datetime.utcnow()
            )
        except Exception as e:
            print(f"Drought prediction error: {e}")
            return None

    def _predict_cyclone(self, request: DisasterPredictRequest) -> Optional[DisasterPrediction]:
        """
        Predict cyclone risk using weather conditions.
        
        Features used: temperature, wind_speed, precipitation
                       + engineered (wind_precip_interaction, temp_wind_ratio)
        """
        if self.models['cyclone'] is None:
            return None

        try:
            data = {
                'temperature': request.weather_data.temperature,
                'wind_speed': request.weather_data.wind_speed,
                'precipitation': request.weather_data.precipitation,
                'humidity': request.weather_data.humidity,
                'pressure': request.weather_data.pressure,
            }

            X = self.preprocessors['cyclone'].prepare_inference_data(data)
            probs = self.models['cyclone'].predict_proba(X)[0]
            cyclone_prob = float(probs[1]) if len(probs) > 1 else 0.0

            # Heuristic Guardrails: Needs strong wind and rain
            if request.weather_data.wind_speed < 40:
                return None

            if cyclone_prob <= 0.05:
                return None

            score = float(round(cyclone_prob * 10, 2))
            population = request.location.population or 100000

            return DisasterPrediction(
                disaster_type=DisasterType.CYCLONE,
                probability=float(round(cyclone_prob, 4)),
                severity_score=score,
                severity_level=self._get_severity_level(score),
                affected_area_km2=self._estimate_affected_area(score, request.location.area_km2 or 80),
                affected_population=self._estimate_affected_population(score, population),
                confidence=0.70,
                risk_factors=[
                    f"Temperature: {request.weather_data.temperature}°C",
                    f"Wind Speed: {request.weather_data.wind_speed} km/h",
                    f"Precipitation: {request.weather_data.precipitation}mm",
                    f"Pressure: {request.weather_data.pressure} hPa",
                ],
                timestamp=datetime.utcnow()
            )
        except Exception as e:
            print(f"Cyclone prediction error: {e}")
            return None

    # ================================================================
    # COMBINED RISK ASSESSMENT
    # ================================================================

    def _compute_combined_risk(self, predictions: List[DisasterPrediction],
                                request: DisasterPredictRequest) -> float:
        """
        Compute overall risk score using the combined meta-model
        or a heuristic fallback.
        """
        # Extract individual probabilities
        prob_map = {p.disaster_type.value: p.probability for p in predictions}

        if self.models['combined'] is not None:
            try:
                combined_scaler_path = os.path.join(self.models_dir, 'combined_scaler.pkl')
                if os.path.exists(combined_scaler_path):
                    scaler = joblib.load(combined_scaler_path)
                else:
                    scaler = None

                is_coastal = 1 if (request.proximity_to_water or 999) < 10 else 0

                features = {
                    'flood_prob': prob_map.get('flood', 0),
                    'earthquake_prob': prob_map.get('earthquake', 0),
                    'tsunami_prob': prob_map.get('tsunami', 0),
                    'drought_prob': prob_map.get('drought', 0),
                    'cyclone_prob': prob_map.get('cyclone', 0),
                    'is_coastal': is_coastal,
                    'elevation': request.elevation or 100,
                    'latitude_abs': abs(request.location.latitude),
                }

                X = pd.DataFrame([features])
                if scaler is not None:
                    X = pd.DataFrame(scaler.transform(X), columns=X.columns)

                risk_prob = self.models['combined'].predict_proba(X)[0]
                high_risk_prob = float(risk_prob[1]) if len(risk_prob) > 1 else float(risk_prob[0])

                return min(100, high_risk_prob * 100)

            except Exception as e:
                print(f"Combined model error: {e}, using heuristic fallback")

        # Heuristic fallback
        if predictions:
            max_risk = max(p.probability * 100 * (1 + p.severity_score / 20) for p in predictions)
            return min(100, max_risk)
        return 0.0

    # ================================================================
    # REPORTING HELPERS
    # ================================================================

    def _generate_recommendation(self, predictions: List[DisasterPrediction]) -> str:
        """Generate actionable recommendation based on predictions."""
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

    def _generate_explanation(self, predictions: List[DisasterPrediction],
                               location: LocationData) -> str:
        """Generate detailed explanation of prediction results."""
        high_risk = [p for p in predictions if p.probability > 0.3]
        if not high_risk:
            return (
                f"Analysis of {location.region_name} shows low risk across all disaster categories. "
                "No immediate action required. Standard monitoring protocols should continue."
            )

        lines = [
            f"Multi-hazard analysis for {location.region_name} "
            f"at ({location.latitude:.2f}, {location.longitude:.2f}):"
        ]
        for pred in sorted(high_risk, key=lambda p: -p.probability):
            lines.append(
                f"\n• {pred.disaster_type.value.upper()}: {pred.probability:.1%} probability, "
                f"severity {pred.severity_score:.1f}/10 ({pred.severity_level.value}). "
                f"Key factors: {', '.join(pred.risk_factors[:3])}"
            )

        top = max(high_risk, key=lambda p: p.severity_score)
        lines.append(
            f"\nPriority: Focus resources on {top.disaster_type.value} preparedness "
            f"for ~{top.affected_population:,} people in {top.affected_area_km2:.0f} km²."
        )
        return " ".join(lines)

    # ================================================================
    # MAIN PREDICTION ENTRY POINT
    # ================================================================

    def predict(self, request: DisasterPredictRequest) -> DisasterPredictResponse:
        """
        Run the full disaster prediction pipeline.
        
        Evaluates all 5 disaster models independently, then combines
        results using the meta-model for overall risk assessment.
        """
        predictions = []

        # Run each specialized model
        flood = self._predict_flood(request)
        if flood:
            predictions.append(flood)

        earthquake = self._predict_earthquake(request)
        if earthquake:
            predictions.append(earthquake)

        tsunami = self._predict_tsunami(request)
        if tsunami:
            predictions.append(tsunami)

        drought = self._predict_drought(request)
        if drought:
            predictions.append(drought)

        cyclone = self._predict_cyclone(request)
        if cyclone:
            predictions.append(cyclone)

        # Sort by probability descending
        predictions.sort(key=lambda p: -p.probability)

        # Combined risk score
        overall_risk = self._compute_combined_risk(predictions, request)

        return DisasterPredictResponse(
            location=request.location,
            predictions=predictions,
            overall_risk_score=float(round(float(overall_risk), 2)),
            recommendation=self._generate_recommendation(predictions),
            ai_explanation=self._generate_explanation(predictions, request.location),
        )


# Singleton instance
disaster_engine = DisasterDetectionEngine()
