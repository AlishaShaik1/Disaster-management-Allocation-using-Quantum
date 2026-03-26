import pandas as pd
import json

metadata = {}
files = {
    'earthquake': 'dataset/earthquake_alert_balanced_dataset.csv',
    'tsunami': 'dataset/earthquake_data_tsunami.csv'
}

for name, path in files.items():
    try:
        df = pd.read_csv(path)
        metadata[name] = df.columns.tolist()
    except Exception as e:
        metadata[name] = str(e)

with open('dataset_columns.json', 'w') as f:
    json.dump(metadata, f, indent=4)
print("Metadata saved to dataset_columns.json")
