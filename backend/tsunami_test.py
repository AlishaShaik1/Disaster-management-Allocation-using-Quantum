import pandas as pd
from sklearn.model_selection import train_test_split
from imblearn.over_sampling import SMOTE
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

path = r"C:\Users\Alisha\Desktop\disater_management_quantum\backend\dataset\earthquake_data_tsunami.csv"
df = pd.read_csv(path)
features = ['magnitude', 'depth', 'latitude', 'longitude']
df = df.dropna(subset=features + ['tsunami'])
X = df[features]
y = df['tsunami']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.1, random_state=42, stratify=y)
smote = SMOTE(random_state=42)
X_train, y_train = smote.fit_resample(X_train, y_train)

model = RandomForestClassifier(n_estimators=300, max_depth=20, min_samples_split=2, 
                               min_samples_leaf=1, class_weight='balanced', random_state=42)
                                       
model.fit(X_train, y_train)
acc = accuracy_score(y_test, model.predict(X_test))
print(f"Tsunami Model Accuracy: {acc * 100:.2f}%")
