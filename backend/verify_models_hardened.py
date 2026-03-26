import joblib
import pandas as pd
from sklearn.metrics import accuracy_score
import os

def log(msg):
    with open('verification_results.txt', 'a') as f:
        f.write(msg + '\n')
    print(msg)

if os.path.exists('verification_results.txt'):
    os.remove('verification_results.txt')

log("Starting verification...")

def test_model(name, dataset, features, target):
    log(f"Testing {name}...")
    try:
        model = joblib.load(f'models/{name}_model.pkl')
        df = pd.read_csv(dataset).dropna(subset=[target])
        # Special check for earthquake label encoding if it's string vs int
        X = df[features]
        y = df[target]
        
        preds = model.predict(X)
        acc = accuracy_score(y, preds)
        log(f"{name} Accuracy: {acc * 100:.2f}%")
    except Exception as e:
        log(f"{name} Error: {e}")

test_model('earthquake', 'dataset/earthquake_alert_balanced_dataset.csv', 
           ['magnitude', 'depth', 'latitude', 'longitude'], 'alert')
test_model('tsunami', 'dataset/earthquake_data_tsunami.csv', 
           ['magnitude', 'depth', 'latitude', 'longitude'], 'tsunami')

log("Verification finished.")
