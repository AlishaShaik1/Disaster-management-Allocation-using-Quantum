import sys
sys.path.insert(0, r'c:\Users\Alisha\Desktop\disater_management_quantum\backend')

print("Testing imports...")
try:
    from app.engines.preprocessing import (
        FloodPreprocessor, EarthquakePreprocessor,
        TsunamiPreprocessor, DroughtPreprocessor, CyclonePreprocessor
    )
    from app.engines.disaster_detection import disaster_engine
    print("SUCCESS: Preprocessors and disaster_engine imported correctly.")
except Exception as e:
    import traceback
    print("ERROR DURING IMPORT:")
    print(traceback.format_exc())
