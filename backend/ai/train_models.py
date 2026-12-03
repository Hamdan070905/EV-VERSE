
import os
import sys
import json

import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from xgboost import XGBRegressor


BACKEND_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.insert(0, BACKEND_DIR)

DATA_PATH = os.path.join(
    BACKEND_DIR, "..", "data", "ev_training_data.csv"
)

MODEL_DIR = os.path.join(
    BACKEND_DIR, "..", "models"
)

os.makedirs(MODEL_DIR, exist_ok=True)

df = pd.read_csv(DATA_PATH)

# Inputs available before a driving simulation.
NUMERIC_FEATURES = [
    "vehicle_mass",
    "drag_coefficient",
    "frontal_area",
    "rolling_resistance",
    "battery_capacity",
    "initial_battery_soc",
    "initial_battery_temperature",
    "ambient_temperature",
    "road_slope"
]

CATEGORICAL_FEATURES = [
    "driver_style",
    "driving_profile"
]

FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES


def create_model():
    preprocessing = ColumnTransformer(
        transformers=[
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                CATEGORICAL_FEATURES
            ),
            (
                "numeric",
                "passthrough",
                NUMERIC_FEATURES
            )
        ]
    )

    regressor = XGBRegressor(
        n_estimators=250,
        max_depth=4,
        learning_rate=0.04,
        subsample=0.85,
        colsample_bytree=0.9,
        objective="reg:squarederror",
        random_state=42,
        n_jobs=-1
    )

    return Pipeline([
        ("preprocessing", preprocessing),
        ("regressor", regressor)
    ])


def train_and_evaluate(name, data, target, filename):

    X = data[FEATURES]
    y = data[target]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42
    )

    model = create_model()

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)

    rmse = mean_squared_error(
        y_test,
        predictions
    ) ** 0.5

    r2 = r2_score(y_test, predictions)

    model_path = os.path.join(
        MODEL_DIR,
        filename
    )

    joblib.dump(model, model_path)

    print("\n----------------------------------------")
    print(name)
    print("----------------------------------------")

    print("Training records:", len(X_train))
    print("Testing records:", len(X_test))
    print("MAE:", round(mae, 4))
    print("RMSE:", round(rmse, 4))
    print("R2 Score:", round(r2, 4))
    print("Model saved:", model_path)

    return {
        "model": name,
        "training_records": len(X_train),
        "testing_records": len(X_test),
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2
    }


print("\n========================================")
print("EVVERSE AI MODEL TRAINING")
print("========================================")

print("Dataset records:", len(df))

# MODEL 1: Energy prediction
energy_data = df.dropna(
    subset=["energy_consumption_per_100km"]
).copy()

energy_metrics = train_and_evaluate(
    "ENERGY CONSUMPTION PREDICTOR",
    energy_data,
    "energy_consumption_per_100km",
    "energy_predictor.pkl"
)

# MODEL 2: Range prediction
range_data = df[
    df["estimated_range_km"].notna()
    & (df["estimated_range_km"] > 0)
].copy()

range_metrics = train_and_evaluate(
    "EV RANGE PREDICTOR",
    range_data,
    "estimated_range_km",
    "range_predictor.pkl"
)

# Save evaluation metrics
metrics = {
    "dataset_records": len(df),
    "energy_model": energy_metrics,
    "range_model": range_metrics
}

metrics_path = os.path.join(
    MODEL_DIR,
    "training_metrics.json"
)

with open(metrics_path, "w") as file:
    json.dump(metrics, file, indent=4)

print("\n========================================")
print("AI TRAINING COMPLETED")
print("========================================")

print("Models directory:", MODEL_DIR)
print("Metrics saved:", metrics_path)
