import joblib
import pandas as pd
from sklearn.metrics import accuracy_score

def test_model(name, dataset, features, target):
    print(f"Testing {name}...")
    model = joblib.load(f'models/{name}_model.pkl')
    df = pd.read_csv(dataset).dropna(subset=[target])
    X = df[features]
    y = df[target]
    
    preds = model.predict(X)
    acc = accuracy_score(y, preds)
    print(f"{name} Accuracy on full set: {acc * 100:.2f}%")

try:
    test_model('earthquake', 'dataset/earthquake_alert_balanced_dataset.csv', 
               ['magnitude', 'depth', 'latitude', 'longitude'], 'alert')
    test_model('tsunami', 'dataset/earthquake_data_tsunami.csv', 
               ['magnitude', 'depth', 'latitude', 'longitude'], 'tsunami')
except Exception as e:
    print(f"Test failed: {e}")
