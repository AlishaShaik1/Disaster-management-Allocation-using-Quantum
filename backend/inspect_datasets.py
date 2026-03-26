import pandas as pd
import os

datasets = [
    "FloodPrediction.csv",
    "earthquake_alert_balanced_dataset.csv",
    "earthquake_data_tsunami.csv"
]

results = []

for d in datasets:
    path = os.path.join("dataset", d)
    if os.path.exists(path):
        df = pd.read_csv(path)
        results.append(f"--- {d} ---")
        results.append(f"Shape: {df.shape}")
        results.append(f"Columns: {df.columns.tolist()}")
        results.append(f"Head:\n{df.head(2).to_string()}")
        results.append(f"Nulls:\n{df.isnull().sum().to_string()}")
        if 'Flood?' in df.columns:
            results.append(f"Flood? value counts:\n{df['Flood?'].value_counts().to_string()}")
        if 'alert' in df.columns:
            results.append(f"alert value counts:\n{df['alert'].value_counts().to_string()}")
        if 'tsunami' in df.columns:
            results.append(f"tsunami value counts:\n{df['tsunami'].value_counts().to_string()}")
        results.append("\n")
    else:
        results.append(f"!!! {d} not found")

with open("dataset_info.txt", "w") as f:
    f.write("\n".join(results))
