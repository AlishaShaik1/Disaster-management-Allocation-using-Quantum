import pandas as pd
import os
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

DATASET_DIR = r'c:\Users\Alisha\Desktop\disater_management_quantum\backend\dataset'
path = os.path.join(DATASET_DIR, 'weather.csv')
df = pd.read_csv(path)
print("Columns:", df.columns.tolist())

df['drought'] = ((df['Data.Precipitation'] < 0.01) & (df['Data.Temperature.Max Temp'] > 85)).astype(int)
features = ['Data.Precipitation', 'Data.Temperature.Avg Temp', 'Data.Temperature.Max Temp', 'Data.Wind.Speed']
df = df.dropna(subset=features)
X = df[features]
y = df['drought']

print("Class distribution:", y.value_counts().to_dict())

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
model = RandomForestClassifier(n_estimators=10, random_state=42)
model.fit(X_train, y_train)
print("Accuracy:", model.score(X_test, y_test)) 
