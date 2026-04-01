import pandas as pd
import os

DATASET_DIR = r'c:\Users\Alisha\Desktop\disater_management_quantum\backend\dataset'

files = [
    'all_month.csv',
    'Amatrice_CAT5.v20210504.csv',
    'weather_data.csv',
    'weather.csv',
    'FloodPrediction.csv',
    'earthquake_alert_balanced_dataset.csv',
    'earthquake_data_tsunami.csv',
    'earthquake_data.csv',
]

for f in files:
    path = os.path.join(DATASET_DIR, f)
    if os.path.exists(path):
        try:
            df = pd.read_csv(path, nrows=2)
            print(f"\n=== {f} ===")
            print(f"Columns: {df.columns.tolist()}")
            print(f"Shape (sampled): {df.shape}")
        except Exception as e:
            print(f"\n=== {f} === ERROR: {e}")
    else:
        print(f"\n=== {f} === NOT FOUND")
