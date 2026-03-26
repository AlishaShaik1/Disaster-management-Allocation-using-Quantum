import pandas as pd
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score

print("Starting Earthquake Diagnostic...")
BASE_DIR = r"c:\Users\Alisha\Desktop\disater_management_quantum\backend"
DATA_PATH = os.path.join(BASE_DIR, "dataset", "earthquake_alert_balanced_dataset.csv")
MODEL_PATH = os.path.join(BASE_DIR, "models", "earthquake_model.pkl")
LOG_PATH = os.path.join(BASE_DIR, "diag_eq.log")

def log(msg):
    with open(LOG_PATH, 'a') as f:
        f.write(msg + "\n")
    print(msg)

try:
    log("Loading data...")
    df = pd.read_csv(DATA_PATH)
    log(f"Rows: {len(df)}")
    
    features = ['magnitude', 'depth']
    X = df[features]
    
    le = LabelEncoder()
    y = le.fit_transform(df['alert'])
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    log("Training model...")
    model = GradientBoostingClassifier(n_estimators=50, max_depth=3)
    model.fit(X_train, y_train)
    
    acc = accuracy_score(y_test, model.predict(X_test))
    log(f"Accuracy: {acc*100:.2f}%")
    
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    log("Saved model.")
    
except Exception as e:
    log(f"ERROR: {e}")
