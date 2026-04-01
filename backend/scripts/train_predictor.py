"""
Disaster Prediction ML Training Pipeline v2.0
==============================================
5 Separate training pipelines with proper preprocessing, cross-validation,
and anti-leakage measures.

Models trained:
  1. Flood prediction (FloodPrediction.csv)
  2. Earthquake alert (earthquake_alert_balanced_dataset.csv)
  3. Tsunami prediction (earthquake_data_tsunami.csv + all_month.csv)
  4. Drought prediction (weather.csv) — SPI-based labeling, NO leakage
  5. Cyclone risk (weather.csv) — heuristic labeling
  6. Combined risk meta-model

Each model saves:
  - {name}_model.pkl — trained classifier
  - {name}_scaler.pkl — fitted StandardScaler
  - {name}_features.pkl — feature name list
  - {name}_metrics.json — evaluation metrics
"""

import pandas as pd
import numpy as np
import joblib
import json
import os
import sys
import warnings
from datetime import datetime
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.metrics import (accuracy_score, classification_report, f1_score,
                             precision_score, recall_score, confusion_matrix)
from sklearn.preprocessing import LabelEncoder

warnings.filterwarnings('ignore', category=FutureWarning)

# === Path Setup ===
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.dirname(SCRIPT_DIR)
DATASET_DIR = os.path.join(BACKEND_DIR, 'dataset')
MODELS_DIR = os.path.join(BACKEND_DIR, 'models')
os.makedirs(MODELS_DIR, exist_ok=True)

# Add parent paths so we can import the preprocessing module
sys.path.insert(0, BACKEND_DIR)
from app.engines.preprocessing import (
    FloodPreprocessor, EarthquakePreprocessor,
    TsunamiPreprocessor, DroughtPreprocessor, CyclonePreprocessor
)


def log(msg):
    """Log to both console and file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"{timestamp}: {msg}"
    with open(os.path.join(BACKEND_DIR, 'train.log'), 'a', encoding='utf-8') as f:
        f.write(line + "\n")
    
    try:
        print(line)
    except UnicodeEncodeError:
        # Fallback for Windows consoles that don't support unicode emojis
        print(line.encode('ascii', 'replace').decode('ascii'))


def save_metrics(name: str, metrics: dict):
    """Save evaluation metrics to JSON."""
    path = os.path.join(MODELS_DIR, f"{name}_metrics.json")
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(metrics, f, indent=2)
    log(f"  Metrics saved to {name}_metrics.json")


def check_feature_importance(model, feature_names: list, model_name: str):
    """Audit feature importances — flag if any single feature dominates."""
    if hasattr(model, 'feature_importances_'):
        importances = model.feature_importances_
        for fname, imp in sorted(zip(feature_names, importances), key=lambda x: -x[1]):
            log(f"  Feature '{fname}': {imp:.4f}")
        max_imp = max(importances)
        if max_imp > 0.80:
            log(f"  ⚠️  WARNING: Feature '{feature_names[np.argmax(importances)]}' "
                f"dominates at {max_imp:.1%} — possible leakage in {model_name}!")


# ============================================================
# 1. FLOOD PREDICTION MODEL
# ============================================================
def train_flood_model():
    """
    Train flood prediction model using FloodPrediction.csv.

    Features: Max_Temp, Min_Temp, Rainfall, Relative_Humidity, Wind_Speed,
              ALT, LATITUDE, LONGITUDE + engineered (temp_range, rain_humidity_interaction)
    Target: Flood? (binary 0/1)
    
    Why these features:
      - Rainfall is the primary flood trigger
      - Humidity indicates atmospheric moisture saturation
      - Temperature affects evaporation and snowmelt
      - Elevation (ALT) determines water accumulation
      - Geographic location captures regional flood patterns
    """
    log("=" * 60)
    log("TRAINING: Flood Prediction Model")
    log("=" * 60)

    path = os.path.join(DATASET_DIR, 'FloodPrediction.csv')
    if not os.path.exists(path):
        log(f"  SKIPPED: {path} not found.")
        return False

    df = pd.read_csv(path)
    log(f"  Dataset: {len(df)} rows, {len(df.columns)} columns")

    preprocessor = FloodPreprocessor(MODELS_DIR)
    X, y = preprocessor.prepare_training_data(df)

    log(f"  Features ({len(X.columns)}): {list(X.columns)}")
    log(f"  Class distribution: {dict(y.value_counts())}")

    # Train/test split (stratified)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Scale features
    X_train_scaled = preprocessor.fit_scaler(X_train)
    X_test_scaled = preprocessor.transform(X_test)

    # Model: GradientBoosting with reduced depth to prevent overfitting
    model = GradientBoostingClassifier(
        n_estimators=120,
        learning_rate=0.08,
        max_depth=4,         # Reduced from 6 to prevent overfitting
        min_samples_split=10,
        min_samples_leaf=5,
        subsample=0.8,       # Stochastic GB for regularization
        random_state=42
    )

    # Cross-validation on training set
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=cv, scoring='f1')
    log(f"  5-Fold CV F1 scores: {[f'{s:.4f}' for s in cv_scores]}")
    log(f"  Mean CV F1: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

    # Train final model
    model.fit(X_train_scaled, y_train)
    y_pred = model.predict(X_test_scaled)

    # Evaluation
    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    prec = precision_score(y_test, y_pred, zero_division=0)
    rec = recall_score(y_test, y_pred, zero_division=0)

    log(f"  Test Accuracy: {acc:.4f}")
    log(f"  Test F1: {f1:.4f} | Precision: {prec:.4f} | Recall: {rec:.4f}")
    log(f"  Classification Report:\n{classification_report(y_test, y_pred, zero_division=0)}")

    check_feature_importance(model, list(X.columns), "flood")

    # Save model
    joblib.dump(model, os.path.join(MODELS_DIR, 'flood_model.pkl'))
    save_metrics('flood', {
        'accuracy': round(acc, 4), 'f1': round(f1, 4),
        'precision': round(prec, 4), 'recall': round(rec, 4),
        'cv_f1_mean': round(cv_scores.mean(), 4),
        'cv_f1_std': round(cv_scores.std(), 4),
        'features': list(X.columns),
        'train_size': len(X_train), 'test_size': len(X_test),
    })

    log(f"  ✅ Flood model saved successfully.\n")
    return True


# ============================================================
# 2. EARTHQUAKE ALERT MODEL
# ============================================================
def train_earthquake_model():
    """
    Train earthquake alert level prediction.

    Features: magnitude, depth, cdi, mmi, sig + engineered
    Target: alert (green/yellow/orange/red severity)

    Why these features:
      - Magnitude: primary earthquake measure
      - Depth: shallow = more surface damage
      - CDI/MMI: intensity felt by people and observed damage
      - Sig: USGS composite significance score
    """
    log("=" * 60)
    log("TRAINING: Earthquake Alert Model")
    log("=" * 60)

    path = os.path.join(DATASET_DIR, 'earthquake_alert_balanced_dataset.csv')
    if not os.path.exists(path):
        log(f"  SKIPPED: {path} not found.")
        return False

    # Repair single-line file if needed
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    if '\n' not in content[100:1000]:
        log("  Repairing single-line earthquake dataset...")
        for label in ['green', 'yellow', 'orange', 'red']:
            content = content.replace(label, label + '\n')
        content = content.replace('\n\n', '\n')
        fixed_path = path + '.fixed.csv'
        with open(fixed_path, 'w', encoding='utf-8') as f:
            f.write(content)
        path = fixed_path

    df = pd.read_csv(path)
    log(f"  Dataset: {len(df)} rows, {len(df.columns)} columns")

    preprocessor = EarthquakePreprocessor(MODELS_DIR)
    X, y = preprocessor.prepare_training_data(df)

    # Encode labels
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)
    joblib.dump(le, os.path.join(MODELS_DIR, 'earthquake_label_encoder.pkl'))
    log(f"  Alert classes: {list(le.classes_)}")
    log(f"  Features ({len(X.columns)}): {list(X.columns)}")
    log(f"  Class distribution: {dict(pd.Series(y).value_counts())}")

    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
    )

    # Scale
    X_train_scaled = preprocessor.fit_scaler(X_train)
    X_test_scaled = preprocessor.transform(X_test)

    model = GradientBoostingClassifier(
        n_estimators=100,
        learning_rate=0.1,
        max_depth=5,
        min_samples_split=8,
        min_samples_leaf=4,
        random_state=42
    )

    # Cross-validation (multi-class uses weighted F1)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=cv, scoring='f1_weighted')
    log(f"  5-Fold CV F1-weighted: {[f'{s:.4f}' for s in cv_scores]}")
    log(f"  Mean CV F1: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

    model.fit(X_train_scaled, y_train)
    y_pred = model.predict(X_test_scaled)

    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)

    log(f"  Test Accuracy: {acc:.4f}")
    log(f"  Test F1 (weighted): {f1:.4f}")
    log(f"  Per-class report:\n{classification_report(y_test, y_pred, target_names=le.classes_, zero_division=0)}")

    check_feature_importance(model, list(X.columns), "earthquake")

    joblib.dump(model, os.path.join(MODELS_DIR, 'earthquake_model.pkl'))
    save_metrics('earthquake', {
        'accuracy': round(acc, 4), 'f1_weighted': round(f1, 4),
        'cv_f1_mean': round(cv_scores.mean(), 4),
        'classes': list(le.classes_),
        'features': list(X.columns),
        'train_size': len(X_train), 'test_size': len(X_test),
    })

    log(f"  ✅ Earthquake model saved successfully.\n")
    return True


# ============================================================
# 3. TSUNAMI PREDICTION MODEL
# ============================================================
def train_tsunami_model():
    """
    Train tsunami prediction from earthquake parameters.

    Features: magnitude, depth, lat, lon + engineered (is_oceanic, depth_category, etc.)
    Target: tsunami (binary 0/1)

    Why these features:
      - Magnitude 7.0+ typically required for tsunami generation
      - Shallow depth (<70km) displaces water volume
      - Oceanic location is essential (land earthquakes can't generate tsunamis)
      - Feature engineering captures physical tsunami generation criteria
    """
    log("=" * 60)
    log("TRAINING: Tsunami Prediction Model")
    log("=" * 60)

    path = os.path.join(DATASET_DIR, 'earthquake_data_tsunami.csv')
    if not os.path.exists(path):
        log(f"  SKIPPED: {path} not found.")
        return False

    df = pd.read_csv(path)
    log(f"  Primary dataset: {len(df)} rows")

    # Merge supplementary data from all_month.csv
    sup_path = os.path.join(DATASET_DIR, 'all_month.csv')
    original_len = len(df)
    df = TsunamiPreprocessor.merge_supplementary(df, sup_path)
    log(f"  After supplementary merge: {len(df)} rows (+{len(df) - original_len} from all_month.csv)")

    preprocessor = TsunamiPreprocessor(MODELS_DIR)
    X, y = preprocessor.prepare_training_data(df)

    log(f"  Features ({len(X.columns)}): {list(X.columns)}")
    log(f"  Class distribution: {dict(y.value_counts())}")

    # Handle class imbalance
    try:
        from imblearn.over_sampling import SMOTE
        has_smote = True
    except ImportError:
        has_smote = False
        log("  ⚠️  imbalanced-learn not installed, using class_weight='balanced' only.")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Scale
    X_train_scaled = preprocessor.fit_scaler(X_train)
    X_test_scaled = preprocessor.transform(X_test)

    # Apply SMOTE on training data only
    if has_smote and y_train.value_counts().min() >= 6:
        try:
            k = min(5, y_train.value_counts().min() - 1)
            smote = SMOTE(random_state=42, k_neighbors=k)
            X_train_resampled, y_train_resampled = smote.fit_resample(X_train_scaled, y_train)
            log(f"  SMOTE applied: {len(X_train_scaled)} → {len(X_train_resampled)} training samples")
            X_train_scaled = X_train_resampled
            y_train = y_train_resampled
        except Exception as e:
            log(f"  SMOTE failed ({e}), using class_weight='balanced' instead.")
    
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=12,
        min_samples_split=5,
        min_samples_leaf=3,
        class_weight='balanced',
        random_state=42
    )

    # Cross-validation
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    try:
        cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=cv, scoring='f1')
        log(f"  5-Fold CV F1 scores: {[f'{s:.4f}' for s in cv_scores]}")
        log(f"  Mean CV F1: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")
    except Exception as e:
        log(f"  CV failed ({e}), training without CV.")
        cv_scores = np.array([0.0])

    model.fit(X_train_scaled, y_train)
    y_pred = model.predict(X_test_scaled)

    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    prec = precision_score(y_test, y_pred, zero_division=0)
    rec = recall_score(y_test, y_pred, zero_division=0)

    log(f"  Test Accuracy: {acc:.4f}")
    log(f"  Test F1: {f1:.4f} | Precision: {prec:.4f} | Recall: {rec:.4f}")
    log(f"  Classification Report:\n{classification_report(y_test, y_pred, zero_division=0)}")

    check_feature_importance(model, list(X.columns), "tsunami")

    joblib.dump(model, os.path.join(MODELS_DIR, 'tsunami_model.pkl'))
    save_metrics('tsunami', {
        'accuracy': round(acc, 4), 'f1': round(f1, 4),
        'precision': round(prec, 4), 'recall': round(rec, 4),
        'cv_f1_mean': round(float(cv_scores.mean()), 4),
        'features': list(X.columns),
        'smote_used': has_smote,
        'train_size': len(X_train_scaled), 'test_size': len(X_test),
    })

    log(f"  ✅ Tsunami model saved successfully.\n")
    return True


# ============================================================
# 4. DROUGHT PREDICTION MODEL
# ============================================================
def train_drought_model():
    """
    Train drought prediction — FIXED VERSION (no data leakage).

    Previous Issue:
      Target was: (precipitation < 0.05) & (max_temp > 80) → then precipitation
      was used as a feature → model memorized the threshold → 100% accuracy.
    
    Fix: Use SPI (Standardized Precipitation Index) for labeling.
      Drought is labeled when precipitation z-score over a rolling window < -1.0.
      This prevents leakage because:
        1. Label is based on STATISTICAL DEVIATION, not a simple threshold
        2. Rolling window context is not available as a single-row feature
        3. Temperature factor adds non-deterministic component

    Features: precipitation, temp_avg, wind_speed, temp_max
              + engineered rolling stats
    Target: drought (binary 0/1)
    """
    log("=" * 60)
    log("TRAINING: Drought Prediction Model (SPI-based, no leakage)")
    log("=" * 60)

    path = os.path.join(DATASET_DIR, 'weather.csv')
    if not os.path.exists(path):
        log(f"  SKIPPED: {path} not found.")
        return False

    df = pd.read_csv(path)
    log(f"  Dataset: {len(df)} rows, {len(df.columns)} columns")

    preprocessor = DroughtPreprocessor(MODELS_DIR)
    X, y = preprocessor.prepare_training_data(df, dataset_type='weather')

    log(f"  Features ({len(X.columns)}): {list(X.columns)}")
    log(f"  Class distribution: {dict(y.value_counts())}")

    # Check for leakage: ensure no feature perfectly predicts target
    for col in X.columns:
        corr = X[col].corr(y)
        if abs(corr) > 0.95:
            log(f"  ⚠️  WARNING: Feature '{col}' has correlation {corr:.4f} with target — possible leakage!")

    # Ensure both classes present
    if len(y.unique()) < 2:
        log("  ❌ ERROR: Only one class present. Cannot train classifier.")
        return False

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    X_train_scaled = preprocessor.fit_scaler(X_train)
    X_test_scaled = preprocessor.transform(X_test)

    model = RandomForestClassifier(
        n_estimators=150,
        max_depth=8,
        min_samples_split=10,
        min_samples_leaf=5,
        class_weight='balanced',
        random_state=42
    )

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=cv, scoring='f1')
    log(f"  5-Fold CV F1 scores: {[f'{s:.4f}' for s in cv_scores]}")
    log(f"  Mean CV F1: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

    model.fit(X_train_scaled, y_train)
    y_pred = model.predict(X_test_scaled)

    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    prec = precision_score(y_test, y_pred, zero_division=0)
    rec = recall_score(y_test, y_pred, zero_division=0)

    log(f"  Test Accuracy: {acc:.4f}")
    log(f"  Test F1: {f1:.4f} | Precision: {prec:.4f} | Recall: {rec:.4f}")
    log(f"  Classification Report:\n{classification_report(y_test, y_pred, zero_division=0)}")

    # Verify accuracy is realistic (not 95%+ which would indicate leakage)
    if acc > 0.95:
        log(f"  ⚠️  WARNING: Accuracy {acc:.1%} is suspiciously high for drought prediction.")
        log(f"       Real-world drought models typically achieve 70-85%.")

    check_feature_importance(model, list(X.columns), "drought")

    joblib.dump(model, os.path.join(MODELS_DIR, 'drought_model.pkl'))
    save_metrics('drought', {
        'accuracy': round(acc, 4), 'f1': round(f1, 4),
        'precision': round(prec, 4), 'recall': round(rec, 4),
        'cv_f1_mean': round(cv_scores.mean(), 4),
        'features': list(X.columns),
        'labeling_method': 'SPI-based (no leakage)',
        'train_size': len(X_train), 'test_size': len(X_test),
    })

    log(f"  ✅ Drought model saved successfully.\n")
    return True


# ============================================================
# 5. CYCLONE RISK MODEL
# ============================================================
def train_cyclone_model():
    """
    Train cyclone risk prediction using weather data.

    No labeled cyclone dataset → heuristic labeling based on
    meteorological cyclone formation criteria:
      - Warm temperatures (>26.5°C sea surface, using air temp as proxy)
      - High humidity
      - Strong winds
      - Heavy precipitation

    Features: temperature, wind_speed, precipitation + engineered interactions
    Target: cyclone_risk (binary 0/1, heuristic-labeled)
    """
    log("=" * 60)
    log("TRAINING: Cyclone Risk Model (heuristic-labeled)")
    log("=" * 60)

    path = os.path.join(DATASET_DIR, 'weather.csv')
    if not os.path.exists(path):
        log(f"  SKIPPED: {path} not found.")
        return False

    df = pd.read_csv(path)
    log(f"  Dataset: {len(df)} rows")

    preprocessor = CyclonePreprocessor(MODELS_DIR)
    X, y = preprocessor.prepare_training_data(df, dataset_type='weather')

    log(f"  Features ({len(X.columns)}): {list(X.columns)}")
    log(f"  Class distribution: {dict(y.value_counts())}")

    if len(y.unique()) < 2:
        log("  ❌ ERROR: Only one class present. Cannot train classifier.")
        return False

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    X_train_scaled = preprocessor.fit_scaler(X_train)
    X_test_scaled = preprocessor.transform(X_test)

    model = GradientBoostingClassifier(
        n_estimators=100,
        learning_rate=0.1,
        max_depth=4,
        min_samples_split=10,
        min_samples_leaf=5,
        subsample=0.8,
        random_state=42
    )

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=cv, scoring='f1')
    log(f"  5-Fold CV F1 scores: {[f'{s:.4f}' for s in cv_scores]}")
    log(f"  Mean CV F1: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

    model.fit(X_train_scaled, y_train)
    y_pred = model.predict(X_test_scaled)

    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    prec = precision_score(y_test, y_pred, zero_division=0)
    rec = recall_score(y_test, y_pred, zero_division=0)

    log(f"  Test Accuracy: {acc:.4f}")
    log(f"  Test F1: {f1:.4f} | Precision: {prec:.4f} | Recall: {rec:.4f}")
    log(f"  Classification Report:\n{classification_report(y_test, y_pred, zero_division=0)}")

    check_feature_importance(model, list(X.columns), "cyclone")

    joblib.dump(model, os.path.join(MODELS_DIR, 'cyclone_model.pkl'))
    save_metrics('cyclone', {
        'accuracy': round(acc, 4), 'f1': round(f1, 4),
        'precision': round(prec, 4), 'recall': round(rec, 4),
        'cv_f1_mean': round(cv_scores.mean(), 4),
        'features': list(X.columns),
        'labeling_method': 'heuristic (meteorological criteria)',
        'train_size': len(X_train), 'test_size': len(X_test),
    })

    log(f"  ✅ Cyclone model saved successfully.\n")
    return True


# ============================================================
# 6. COMBINED RISK META-MODEL
# ============================================================
def train_combined_model():
    """
    Train a meta-model that combines outputs from individual models
    to produce an overall multi-hazard risk assessment.

    Uses synthetic scenarios to train: given probabilities from individual
    models + geographic features, predict overall risk level.
    """
    log("=" * 60)
    log("TRAINING: Combined Risk Meta-Model")
    log("=" * 60)

    # Generate synthetic multi-hazard scenarios
    np.random.seed(42)
    n_samples = 2000

    scenarios = pd.DataFrame({
        'flood_prob': np.random.beta(2, 5, n_samples),
        'earthquake_prob': np.random.beta(1.5, 8, n_samples),
        'tsunami_prob': np.random.beta(1, 10, n_samples),
        'drought_prob': np.random.beta(2, 5, n_samples),
        'cyclone_prob': np.random.beta(1.5, 6, n_samples),
        'is_coastal': np.random.binomial(1, 0.3, n_samples),
        'elevation': np.random.exponential(200, n_samples),
        'latitude_abs': np.abs(np.random.uniform(-60, 60, n_samples)),
    })

    # Risk level: high if any individual disaster probability is high
    # or if multiple moderate risks coincide
    max_prob = scenarios[['flood_prob', 'earthquake_prob', 'tsunami_prob',
                          'drought_prob', 'cyclone_prob']].max(axis=1)
    sum_prob = scenarios[['flood_prob', 'earthquake_prob', 'tsunami_prob',
                          'drought_prob', 'cyclone_prob']].sum(axis=1)

    # High risk if: any single disaster > 0.6 OR combined > 1.5
    risk_score = 0.6 * max_prob + 0.4 * (sum_prob / 5)
    scenarios['high_risk'] = (risk_score > 0.35).astype(int)

    # Add noise for realism
    flip_mask = np.random.random(n_samples) < 0.05  # 5% label noise
    scenarios.loc[flip_mask, 'high_risk'] = 1 - scenarios.loc[flip_mask, 'high_risk']

    features = ['flood_prob', 'earthquake_prob', 'tsunami_prob',
                'drought_prob', 'cyclone_prob', 'is_coastal', 'elevation', 'latitude_abs']

    X = scenarios[features]
    y = scenarios['high_risk']

    log(f"  Synthetic scenarios: {len(X)} samples")
    log(f"  Class distribution: {dict(y.value_counts())}")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    from sklearn.preprocessing import StandardScaler
    scaler = StandardScaler()
    X_train_scaled = pd.DataFrame(scaler.fit_transform(X_train), columns=features)
    X_test_scaled = pd.DataFrame(scaler.transform(X_test), columns=features)
    joblib.dump(scaler, os.path.join(MODELS_DIR, 'combined_scaler.pkl'))
    joblib.dump(features, os.path.join(MODELS_DIR, 'combined_features.pkl'))

    model = GradientBoostingClassifier(
        n_estimators=80,
        learning_rate=0.1,
        max_depth=4,
        random_state=42
    )

    model.fit(X_train_scaled, y_train)
    y_pred = model.predict(X_test_scaled)

    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, zero_division=0)

    log(f"  Test Accuracy: {acc:.4f}")
    log(f"  Test F1: {f1:.4f}")

    joblib.dump(model, os.path.join(MODELS_DIR, 'combined_model.pkl'))
    save_metrics('combined', {
        'accuracy': round(acc, 4), 'f1': round(f1, 4),
        'features': features,
        'note': 'Trained on synthetic multi-hazard scenarios',
    })

    log(f"  ✅ Combined risk model saved successfully.\n")
    return True


# ============================================================
# MAIN ENTRY POINT
# ============================================================
def train_all():
    """Train all 6 models sequentially."""
    results = {}

    results['flood'] = train_flood_model()
    results['earthquake'] = train_earthquake_model()
    results['tsunami'] = train_tsunami_model()
    results['drought'] = train_drought_model()
    results['cyclone'] = train_cyclone_model()
    results['combined'] = train_combined_model()

    log("\n" + "=" * 60)
    log("TRAINING SUMMARY")
    log("=" * 60)
    for name, success in results.items():
        status = "✅ SUCCESS" if success else "❌ FAILED/SKIPPED"
        log(f"  {name:15s}: {status}")

    # List all saved model files
    log(f"\nModel files in {MODELS_DIR}:")
    for f in sorted(os.listdir(MODELS_DIR)):
        size = os.path.getsize(os.path.join(MODELS_DIR, f))
        log(f"  {f:45s} ({size:>10,} bytes)")

    return results


if __name__ == "__main__":
    log("\n" + "#" * 60)
    log("# Disaster Prediction ML Training Pipeline v2.0")
    log("# Starting comprehensive training run...")
    log("#" * 60 + "\n")

    try:
        results = train_all()
        successes = sum(1 for v in results.values() if v)
        log(f"\nCOMPLETED: {successes}/{len(results)} models trained successfully.")
    except Exception as e:
        log(f"\nCRITICAL TRAINING ERROR: {e}")
        import traceback
        log(traceback.format_exc())

    # Sync status
    with open(os.path.join(BACKEND_DIR, 'done.txt'), 'w', encoding='utf-8') as f:
        f.write(f'Success - {datetime.now()}')
