import joblib
import pandas as pd

import os

MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "disaster_model.pkl")

try:
    model = joblib.load(MODEL_PATH)
    print("Classes found in model:", model.classes_)
    
    # Test Earthquake
    test_eq = pd.DataFrame([{
        'temperature': 25.0, 'humidity': 40.0, 'wind_speed': 10.0, 'precipitation': 0.0, 'pressure': 1015.0,
        'elevation': 100.0, 'proximity_to_water': 50.0, 'vegetation_index': 0.5, 'seismic_activity': 7.2,
        'historical_events': 5, 'population': 100000
    }])
    
    # Test Flood
    test_fl = pd.DataFrame([{
        'temperature': 25.0, 'humidity': 95.0, 'wind_speed': 20.0, 'precipitation': 150.0, 'pressure': 1000.0,
        'elevation': 10.0, 'proximity_to_water': 1.0, 'vegetation_index': 0.5, 'seismic_activity': 0.5,
        'historical_events': 5, 'population': 100000
    }])
    
    print("Prediction (Eq):", model.predict(test_eq))
    print("Prediction (Fl):", model.predict(test_fl))
except Exception as e:
    print("Error:", e)
