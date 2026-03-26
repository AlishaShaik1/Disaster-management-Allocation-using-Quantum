import os
import pandas as pd
import numpy as np

def diag():
    print("Starting Diagnostic...")
    dataset_dir = r"C:\Users\Alisha\Desktop\disater_management_quantum\backend\dataset"
    
    # 1. Check Flood
    f_path = os.path.join(dataset_dir, 'FloodPrediction.csv')
    if os.path.exists(f_path):
        df = pd.read_csv(f_path)
        print(f"Flood dataset: {df.shape}, Classes: {df['Flood?'].value_counts().to_dict()}")
    
    # 2. Check Earthquake
    e_path = os.path.join(dataset_dir, 'earthquake_alert_balanced_dataset.csv')
    if os.path.exists(e_path):
        with open(e_path, 'r') as f:
            content = f.read()
        print(f"Earthquake raw size: {len(content)}")
        if '\n' not in content[100:1000]:
            print("Earthquake STILL CORRUPT (single line)")
        else:
            df = pd.read_csv(e_path)
            print(f"Earthquake dataset: {df.shape}")

    # 3. Check Tsunami
    t_path = os.path.join(dataset_dir, 'earthquake_data_tsunami.csv')
    if os.path.exists(t_path):
        df = pd.read_csv(t_path)
        print(f"Tsunami dataset: {df.shape}, Classes: {df['tsunami'].value_counts().to_dict()}")

if __name__ == "__main__":
    diag()
