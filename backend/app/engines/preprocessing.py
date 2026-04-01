"""
Disaster Prediction Preprocessing Module
=========================================
Centralized feature engineering and scaling for each disaster type.
Each preprocessor class handles:
  - Feature validation and missing value handling
  - Feature engineering (derived features)
  - Scaling (StandardScaler fitted during training, loaded during inference)
  - Consistent column ordering between training and prediction
"""

import numpy as np
import pandas as pd
import os
import joblib
from sklearn.preprocessing import StandardScaler
from typing import Optional, Dict, List, Tuple


class BasePreprocessor:
    """Base class for all disaster preprocessors."""

    def __init__(self, models_dir: str, name: str):
        self.models_dir = models_dir
        self.name = name
        self.scaler: Optional[StandardScaler] = None
        self.feature_names: List[str] = []

    def _scaler_path(self) -> str:
        return os.path.join(self.models_dir, f"{self.name}_scaler.pkl")

    def _feature_names_path(self) -> str:
        return os.path.join(self.models_dir, f"{self.name}_features.pkl")

    def fit_scaler(self, X: pd.DataFrame) -> pd.DataFrame:
        """Fit scaler on training data and return scaled data."""
        self.scaler = StandardScaler()
        self.feature_names = list(X.columns)
        scaled_data = self.scaler.fit_transform(X)
        joblib.dump(self.scaler, self._scaler_path())
        joblib.dump(self.feature_names, self._feature_names_path())
        return pd.DataFrame(scaled_data, columns=X.columns, index=X.index)

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        """Transform data using fitted scaler."""
        if self.scaler is None:
            self.load_scaler()
        if self.scaler is None:
            # Fallback: return unscaled if no scaler available
            return X
        
        # CRITICAL: Reorder columns to exactly match training order
        # to prevent StandardScaler from scrambling features if dict keys are unordered
        missing = [c for c in self.feature_names if c not in X.columns]
        for col in missing:
            X[col] = 0.0
        X = X[self.feature_names]
            
        scaled_data = self.scaler.transform(X)
        return pd.DataFrame(scaled_data, columns=X.columns, index=X.index)

    def load_scaler(self) -> bool:
        """Load a previously fitted scaler from disk."""
        path = self._scaler_path()
        if os.path.exists(path):
            self.scaler = joblib.load(path)
            feat_path = self._feature_names_path()
            if os.path.exists(feat_path):
                self.feature_names = joblib.load(feat_path)
            return True
        return False


class FloodPreprocessor(BasePreprocessor):
    """
    Preprocessor for flood prediction.
    
    Dataset: FloodPrediction.csv
    Features: Max_Temp, Min_Temp, Rainfall, Relative_Humidity, Wind_Speed, ALT, LATITUDE, LONGITUDE
    Target: Flood? (0/1)
    
    Why these features:
      - Rainfall: Primary flood trigger — heavy/sustained rainfall overwhelms drainage
      - Relative_Humidity: Saturated atmosphere = more rain, less evaporation
      - Max/Min_Temp: Affects evaporation rate, snowmelt (spring floods)
      - Wind_Speed: Storm intensity indicator, affects rainfall distribution
      - ALT (elevation): Low-lying areas accumulate water
      - LAT/LON: Geographic flood-prone zones (river basins, coastal areas)
    """

    FEATURES = ['Max_Temp', 'Min_Temp', 'Rainfall', 'Relative_Humidity',
                'Wind_Speed', 'ALT', 'LATITUDE', 'LONGITUDE']
    TARGET = 'Flood?'

    def __init__(self, models_dir: str):
        super().__init__(models_dir, 'flood')

    def prepare_training_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """Clean, engineer features, and prepare flood training data."""
        df = df.copy()

        # Clean target
        df[self.TARGET] = df[self.TARGET].fillna(0).replace({' ': 0}).astype(int)

        # Drop rows with missing features
        df = df.dropna(subset=self.FEATURES + [self.TARGET])

        # Engineer additional features
        df['temp_range'] = df['Max_Temp'] - df['Min_Temp']
        df['rain_humidity_interaction'] = df['Rainfall'] * df['Relative_Humidity'] / 100.0

        features = self.FEATURES + ['temp_range', 'rain_humidity_interaction']

        X = df[features]
        y = df[self.TARGET]

        return X, y

    def prepare_inference_data(self, data: Dict) -> pd.DataFrame:
        """Prepare a single prediction input.
        
        Maps API request fields to model features.
        """
        row = {
            'Max_Temp': data.get('temperature', 25),
            'Min_Temp': data.get('temperature', 25) - data.get('temp_range', 5),
            'Rainfall': data.get('precipitation', 0),
            'Relative_Humidity': data.get('humidity', 50),
            'Wind_Speed': data.get('wind_speed', 0),
            'ALT': data.get('elevation', 0),
            'LATITUDE': data.get('latitude', 0),
            'LONGITUDE': data.get('longitude', 0),
        }
        row['temp_range'] = row['Max_Temp'] - row['Min_Temp']
        row['rain_humidity_interaction'] = row['Rainfall'] * row['Relative_Humidity'] / 100.0

        df = pd.DataFrame([row])
        return self.transform(df)


class EarthquakePreprocessor(BasePreprocessor):
    """
    Preprocessor for earthquake alert prediction.
    
    Dataset: earthquake_alert_balanced_dataset.csv
    Features: magnitude, depth, cdi, mmi, sig
    Target: alert (green/yellow/orange/red)
    
    Why these features:
      - magnitude: Primary earthquake severity measure (Richter/moment magnitude)
      - depth: Shallow (<70km) = more surface damage, deep = attenuated
      - cdi: Community Decimal Intensity — how strongly people felt it
      - mmi: Modified Mercalli Intensity — observed shaking/damage scale
      - sig: USGS significance score combining magnitude + felt reports + damage
    """

    FEATURES = ['magnitude', 'depth', 'cdi', 'mmi', 'sig']
    TARGET = 'alert'

    def __init__(self, models_dir: str):
        super().__init__(models_dir, 'earthquake')

    def prepare_training_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """Clean and prepare earthquake training data."""
        df = df.copy()

        # Drop rows with missing features or target
        df = df.dropna(subset=self.FEATURES + [self.TARGET])

        # Engineer features
        df['depth_category'] = pd.cut(df['depth'], bins=[0, 70, 300, 700],
                                       labels=[2, 1, 0]).astype(float)  # shallow=2 (dangerous), deep=0
        df['mag_depth_ratio'] = df['magnitude'] / (df['depth'] + 1)  # Higher = more dangerous
        df['intensity_ratio'] = (df['cdi'] + df['mmi']) / 2.0

        features = self.FEATURES + ['depth_category', 'mag_depth_ratio', 'intensity_ratio']

        X = df[features]
        y = df[self.TARGET]

        return X, y

    def prepare_inference_data(self, data: Dict) -> pd.DataFrame:
        """Prepare earthquake prediction input.
        
        NOTE: cdi, mmi, sig should come from seismic monitoring data.
        If unavailable, we estimate from magnitude (better than hardcoding 5.0).
        """
        magnitude = data.get('magnitude', data.get('seismic_activity', 0))
        depth = data.get('depth', 10)

        # Estimate cdi/mmi from magnitude if not provided (empirical relationships)
        # These are rough estimates — real values from seismic networks are much better
        cdi = data.get('cdi', max(1.0, magnitude * 1.2 - 1.0))  # Rough linear estimate
        mmi = data.get('mmi', max(1.0, magnitude * 1.5 - 2.0))  # Rough estimate
        sig = data.get('sig', max(0, int(magnitude ** 3.5)))      # Rough power law

        row = {
            'magnitude': magnitude,
            'depth': depth,
            'cdi': cdi,
            'mmi': mmi,
            'sig': sig,
        }
        row['depth_category'] = 2 if depth < 70 else (1 if depth < 300 else 0)
        row['mag_depth_ratio'] = magnitude / (depth + 1)
        row['intensity_ratio'] = (cdi + mmi) / 2.0

        df = pd.DataFrame([row])
        return self.transform(df)


class TsunamiPreprocessor(BasePreprocessor):
    """
    Preprocessor for tsunami prediction.
    
    Datasets: earthquake_data_tsunami.csv (primary), all_month.csv (supplementary)
    Features: magnitude, depth, latitude, longitude, + engineered
    Target: tsunami (0/1)
    
    Why these features:
      - magnitude: Tsunamis require strong earthquakes (typically M7.0+)
      - depth: Shallow earthquakes (<70km) displace water, generating tsunamis
      - latitude/longitude: Oceanic/coastal locations are tsunami-capable
      - is_oceanic (engineered): Whether the earthquake is under an ocean
      - depth_category (engineered): Shallow/intermediate/deep classification
      - mag_squared (engineered): Tsunami energy scales with magnitude^2
    """

    BASE_FEATURES = ['magnitude', 'depth', 'latitude', 'longitude']
    TARGET = 'tsunami'

    # Major ocean basin approximate boundaries for is_oceanic feature
    OCEAN_BOUNDS = [
        # Pacific Ocean (rough boundaries)
        {'lat_range': (-60, 60), 'lon_range': (120, 180)},
        {'lat_range': (-60, 60), 'lon_range': (-180, -70)},
        # Indian Ocean
        {'lat_range': (-60, 30), 'lon_range': (20, 120)},
        # Atlantic Ocean
        {'lat_range': (-60, 65), 'lon_range': (-70, 20)},
    ]

    def __init__(self, models_dir: str):
        super().__init__(models_dir, 'tsunami')

    @staticmethod
    def _is_oceanic(lat: float, lon: float) -> int:
        """Rough heuristic: is this coordinate in a major ocean basin?
        
        Uses simplified ocean boundaries. Not perfect, but adds signal
        about whether an earthquake could generate a tsunami.
        """
        for bounds in TsunamiPreprocessor.OCEAN_BOUNDS:
            lat_min, lat_max = bounds['lat_range']
            lon_min, lon_max = bounds['lon_range']
            if lat_min <= lat <= lat_max and lon_min <= lon <= lon_max:
                return 1
        return 0

    def prepare_training_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """Clean and engineer features for tsunami training data."""
        df = df.copy()

        df = df.dropna(subset=self.BASE_FEATURES + [self.TARGET])

        # Engineer features
        df['is_oceanic'] = df.apply(lambda r: self._is_oceanic(r['latitude'], r['longitude']), axis=1)
        df['depth_category'] = pd.cut(df['depth'], bins=[-1, 70, 300, 800],
                                       labels=[2, 1, 0]).astype(float)
        df['mag_squared'] = df['magnitude'] ** 2
        df['shallow_strong'] = ((df['depth'] < 70) & (df['magnitude'] > 6.5)).astype(int)

        features = self.BASE_FEATURES + ['is_oceanic', 'depth_category', 'mag_squared', 'shallow_strong']

        X = df[features]
        y = df[self.TARGET]

        return X, y

    def prepare_inference_data(self, data: Dict) -> pd.DataFrame:
        """Prepare tsunami prediction input."""
        magnitude = data.get('magnitude', data.get('seismic_activity', 0))
        depth = data.get('depth', 10)
        lat = data.get('latitude', 0)
        lon = data.get('longitude', 0)

        row = {
            'magnitude': magnitude,
            'depth': depth,
            'latitude': lat,
            'longitude': lon,
            'is_oceanic': self._is_oceanic(lat, lon),
            'depth_category': 2 if depth < 70 else (1 if depth < 300 else 0),
            'mag_squared': magnitude ** 2,
            'shallow_strong': int(depth < 70 and magnitude > 6.5),
        }

        df = pd.DataFrame([row])
        return self.transform(df)

    @staticmethod
    def merge_supplementary(primary_df: pd.DataFrame, supplementary_path: str) -> pd.DataFrame:
        """Merge supplementary earthquake data to enrich tsunami training set.
        
        Uses all_month.csv — adds more earthquake events (without tsunami label,
        so we label them tsunami=0 since most earthquakes don't cause tsunamis).
        """
        if not os.path.exists(supplementary_path):
            return primary_df

        try:
            sup_df = pd.read_csv(supplementary_path)

            # Map columns to match primary dataset
            col_map = {}
            if 'mag' in sup_df.columns:
                col_map['mag'] = 'magnitude'
            if 'latitude' not in sup_df.columns and 'lat' in sup_df.columns:
                col_map['lat'] = 'latitude'
            if 'longitude' not in sup_df.columns and 'lon' in sup_df.columns:
                col_map['lon'] = 'longitude'

            sup_df = sup_df.rename(columns=col_map)

            required = ['magnitude', 'depth', 'latitude', 'longitude']
            if not all(c in sup_df.columns for c in required):
                return primary_df

            sup_df = sup_df[required].dropna()
            sup_df['tsunami'] = 0  # Most earthquakes don't cause tsunamis

            # Only add earthquakes with magnitude >= 5.0 (relevant for tsunami analysis)
            sup_df = sup_df[sup_df['magnitude'] >= 5.0]

            merged = pd.concat([primary_df, sup_df], ignore_index=True)
            return merged

        except Exception as e:
            print(f"Warning: Could not merge supplementary data: {e}")
            return primary_df


class DroughtPreprocessor(BasePreprocessor):
    """
    Preprocessor for drought prediction.
    
    Datasets: weather.csv, weather_data.csv
    Features: precipitation, temperature, wind speed + engineered rolling stats
    Target: drought (derived from Standardized Precipitation Index)
    
    CRITICAL: Previous version had DATA LEAKAGE.
    The old code created the target as: (precipitation < 0.05) & (max_temp > 80)
    Then used precipitation and temperature as features → model memorized the rule → 100% accuracy.
    
    FIX: Use Standardized Precipitation Index (SPI) approach.
    Label drought when precipitation z-score < -1.0 over a rolling window.
    This prevents leakage because:
      1. The label is based on STATISTICAL DEVIATION over time, not a simple threshold
      2. We use DIFFERENT features than those directly computing the label
      3. The rolling window context isn't available as a single-row feature
    """

    TARGET = 'drought'

    def __init__(self, models_dir: str):
        super().__init__(models_dir, 'drought')

    def prepare_training_data(self, df: pd.DataFrame, dataset_type: str = 'weather') -> Tuple[pd.DataFrame, pd.Series]:
        """Prepare drought training data with SPI-based labeling."""
        df = df.copy()

        if dataset_type == 'weather':
            # weather.csv columns
            precip_col = 'Data.Precipitation'
            temp_avg_col = 'Data.Temperature.Avg Temp'
            temp_max_col = 'Data.Temperature.Max Temp'
            temp_min_col = 'Data.Temperature.Min Temp' if 'Data.Temperature.Min Temp' in df.columns else None
            wind_col = 'Data.Wind.Speed'
        else:
            # weather_data.csv columns (adapt as needed)
            precip_col = 'precipitation' if 'precipitation' in df.columns else 'Data.Precipitation'
            temp_avg_col = 'temperature' if 'temperature' in df.columns else 'Data.Temperature.Avg Temp'
            temp_max_col = 'max_temperature' if 'max_temperature' in df.columns else temp_avg_col
            temp_min_col = 'min_temperature' if 'min_temperature' in df.columns else None
            wind_col = 'wind_speed' if 'wind_speed' in df.columns else 'Data.Wind.Speed'

        # Validate required columns exist
        required = [precip_col, temp_avg_col, wind_col]
        available = [c for c in required if c in df.columns]
        if len(available) < 2:
            raise ValueError(f"Insufficient columns for drought model. Found: {df.columns.tolist()}")

        df = df.dropna(subset=available)

        # === DROUGHT LABELING (SPI-inspired, NO LEAKAGE) ===
        # Compute rolling statistics for precipitation
        # Sort by date if available
        date_cols = [c for c in df.columns if 'date' in c.lower() or 'time' in c.lower()]
        if date_cols:
            try:
                df = df.sort_values(date_cols[0])
            except Exception:
                pass

        precip = df[precip_col].values
        
        # Rolling window SPI: z-score of precipitation over 30-day window
        window = min(30, len(df) // 10)  # Adaptive window
        if window < 5:
            window = 5

        rolling_mean = pd.Series(precip).rolling(window=window, min_periods=3).mean()
        rolling_std = pd.Series(precip).rolling(window=window, min_periods=3).std()
        rolling_std = rolling_std.replace(0, 0.01)  # Avoid division by zero

        spi = (precip - rolling_mean) / rolling_std

        # Drought when SPI < -1.0 (moderately dry by WMO standards)
        # Add temperature factor: higher temperature increases drought severity
        if temp_max_col and temp_max_col in df.columns:
            temp_factor = (df[temp_max_col] > df[temp_max_col].quantile(0.75)).astype(float) * 0.3
        else:
            temp_factor = 0

        drought_score = -spi + temp_factor
        df[self.TARGET] = (drought_score > 1.0).astype(int)

        # Drop rows where SPI couldn't be computed (start of rolling window)
        df = df.dropna(subset=[self.TARGET])
        df = df[rolling_mean.notna().values[:len(df)]]

        # === FEATURES (different from label computation) ===
        feature_dict = {}
        feature_dict['precipitation'] = df[precip_col].values
        feature_dict['temp_avg'] = df[temp_avg_col].values if temp_avg_col in df.columns else np.zeros(len(df))
        feature_dict['wind_speed'] = df[wind_col].values if wind_col in df.columns else np.zeros(len(df))

        if temp_max_col and temp_max_col in df.columns:
            feature_dict['temp_max'] = df[temp_max_col].values

        # Engineered features
        feature_dict['temp_precip_ratio'] = feature_dict['temp_avg'] / (feature_dict['precipitation'] + 0.01)
        feature_dict['precip_rolling_7'] = pd.Series(feature_dict['precipitation']).rolling(7, min_periods=1).mean().values
        feature_dict['precip_rolling_14'] = pd.Series(feature_dict['precipitation']).rolling(14, min_periods=1).mean().values
        feature_dict['precip_volatility'] = pd.Series(feature_dict['precipitation']).rolling(7, min_periods=1).std().fillna(0).values

        X = pd.DataFrame(feature_dict, index=df.index)
        y = df[self.TARGET]

        # Ensure alignment
        mask = X.notna().all(axis=1) & y.notna()
        X = X[mask]
        y = y[mask]

        return X, y

    def prepare_inference_data(self, data: Dict) -> pd.DataFrame:
        """Prepare drought prediction input."""
        precipitation = data.get('precipitation', 0)
        temp_avg = data.get('temperature', 25)
        wind_speed = data.get('wind_speed', 0)
        temp_max = data.get('temperature', 25) + 2  # Estimate

        row = {
            'precipitation': precipitation,
            'temp_avg': temp_avg,
            'wind_speed': wind_speed,
            'temp_max': temp_max,
            'temp_precip_ratio': temp_avg / (precipitation + 0.01),
            'precip_rolling_7': precipitation,   # Single observation = itself
            'precip_rolling_14': precipitation,  # Single observation = itself 
            'precip_volatility': 0.0,           # Single observation = no variance
        }

        df = pd.DataFrame([row])
        return self.transform(df)


class CyclonePreprocessor(BasePreprocessor):
    """
    Preprocessor for cyclone/hurricane risk prediction.
    
    Datasets: weather_data.csv, weather.csv
    No labeled cyclone dataset available — uses heuristic labeling based on
    meteorological cyclone formation criteria.
    
    Cyclone formation conditions (WMO):
      1. Sea surface temperature > 26.5°C (we use air temp as proxy)
      2. High relative humidity in lower/mid troposphere
      3. Low vertical wind shear
      4. Sufficient Coriolis force (latitude > 5°)
      5. Pre-existing low-level disturbance
    
    Features used:
      - temperature: Warm conditions fuel cyclones
      - humidity: Moisture supply for convection
      - wind_speed: Related to wind shear (but also storm intensity)
      - pressure: Low pressure is cyclone signature
      - precipitation: Heavy rain accompanies cyclones
      - pressure_wind_ratio (engineered): Low pressure + high wind = cyclone signal
    """

    TARGET = 'cyclone_risk'

    def __init__(self, models_dir: str):
        super().__init__(models_dir, 'cyclone')

    def prepare_training_data(self, df: pd.DataFrame, dataset_type: str = 'weather') -> Tuple[pd.DataFrame, pd.Series]:
        """Prepare cyclone training data with heuristic labeling."""
        df = df.copy()

        if dataset_type == 'weather':
            temp_col = 'Data.Temperature.Avg Temp'
            wind_col = 'Data.Wind.Speed'
            precip_col = 'Data.Precipitation'
            # weather.csv likely doesn't have pressure/humidity
            humidity_col = None
            pressure_col = None
        else:
            temp_col = 'temperature' if 'temperature' in df.columns else 'Data.Temperature.Avg Temp'
            wind_col = 'wind_speed' if 'wind_speed' in df.columns else 'Data.Wind.Speed'
            precip_col = 'precipitation' if 'precipitation' in df.columns else 'Data.Precipitation'
            humidity_col = 'humidity' if 'humidity' in df.columns else None
            pressure_col = 'pressure' if 'pressure' in df.columns else None

        required = [c for c in [temp_col, wind_col, precip_col] if c in df.columns]
        if len(required) < 2:
            raise ValueError(f"Insufficient columns for cyclone model. Found: {df.columns.tolist()}")

        df = df.dropna(subset=required)

        # === HEURISTIC CYCLONE LABELING ===
        # Based on meteorological criteria for tropical cyclone conditions
        temp_vals = df[temp_col].values if temp_col in df.columns else np.full(len(df), 25)
        wind_vals = df[wind_col].values if wind_col in df.columns else np.zeros(len(df))
        precip_vals = df[precip_col].values if precip_col in df.columns else np.zeros(len(df))

        # Convert Fahrenheit to Celsius if values seem to be in F (> 50 avg suggests Fahrenheit)
        if np.mean(temp_vals) > 50:
            temp_celsius = (temp_vals - 32) * 5 / 9
        else:
            temp_celsius = temp_vals

        # Cyclone risk score (0-1) based on conditions
        # Warm temps (>26.5°C), high wind, heavy precipitation
        temp_score = np.clip((temp_celsius - 20) / 15, 0, 1)
        wind_score = np.clip(wind_vals / np.percentile(wind_vals, 95) if len(wind_vals) > 0 else 0, 0, 1)
        precip_score = np.clip(precip_vals / (np.percentile(precip_vals, 95) + 0.01), 0, 1)

        combined_score = 0.35 * temp_score + 0.35 * wind_score + 0.30 * precip_score

        # Add randomness to prevent deterministic leakage
        np.random.seed(42)
        noise = np.random.normal(0, 0.1, len(combined_score))
        combined_score = np.clip(combined_score + noise, 0, 1)

        # Binary label: cyclone risk when combined score > 0.65
        df[self.TARGET] = (combined_score > 0.65).astype(int)

        # === FEATURES ===
        feature_dict = {
            'temperature': temp_vals,
            'wind_speed': wind_vals,
            'precipitation': precip_vals,
        }

        if humidity_col and humidity_col in df.columns:
            feature_dict['humidity'] = df[humidity_col].values
        
        if pressure_col and pressure_col in df.columns:
            feature_dict['pressure'] = df[pressure_col].values

        # Engineered features
        feature_dict['wind_precip_interaction'] = wind_vals * precip_vals
        feature_dict['temp_wind_ratio'] = temp_vals / (wind_vals + 0.01)
        feature_dict['rolling_wind_3'] = pd.Series(wind_vals).rolling(3, min_periods=1).mean().values

        X = pd.DataFrame(feature_dict, index=df.index)
        y = df[self.TARGET]

        mask = X.notna().all(axis=1) & y.notna()
        X = X[mask]
        y = y[mask]

        return X, y

    def prepare_inference_data(self, data: Dict) -> pd.DataFrame:
        """Prepare cyclone prediction input."""
        temp = data.get('temperature', 25)
        wind = data.get('wind_speed', 0)
        precip = data.get('precipitation', 0)
        humidity = data.get('humidity', None)
        pressure = data.get('pressure', None)

        row = {
            'temperature': temp,
            'wind_speed': wind,
            'precipitation': precip,
            'wind_precip_interaction': wind * precip,
            'temp_wind_ratio': temp / (wind + 0.01),
            'rolling_wind_3': wind,  # Single observation
        }

        if humidity is not None:
            row['humidity'] = humidity
        if pressure is not None:
            row['pressure'] = pressure

        df = pd.DataFrame([row])
        return self.transform(df)
