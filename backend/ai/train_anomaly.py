
import os
import sys
import json
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    confusion_matrix,
    classification_report,
    accuracy_score
)

BACKEND_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

ROOT_DIR = os.path.dirname(BACKEND_DIR)

DATA_PATH = os.path.join(
    ROOT_DIR, "data", "ev_anomaly_data.csv"
)

MODEL_PATH = os.path.join(
    ROOT_DIR, "models", "anomaly_detector.pkl"
)

METRICS_PATH = os.path.join(
    ROOT_DIR, "models", "anomaly_metrics.json"
)

FEATURES = [
    "battery_temperature",
    "battery_voltage",
    "battery_current",
    "motor_power_kw",
    "battery_soc",
    "battery_power_kw"
]

def train_model():

    print("\n================================")
    print("EVVERSE SUPERVISED ANOMALY MODEL")
    print("================================")

    df = pd.read_csv(DATA_PATH)

    X = df[FEATURES]
    y = df["anomaly_label"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=300,
        max_depth=10,
        min_samples_split=4,
        min_samples_leaf=2,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    matrix = confusion_matrix(
        y_test,
        predictions
    )

    report = classification_report(
        y_test,
        predictions,
        target_names=["Normal", "Anomaly"],
        output_dict=True,
        zero_division=0
    )

    print("\nConfusion Matrix:")
    print(matrix)

    print("\nClassification Report:")
    print(
        classification_report(
            y_test,
            predictions,
            target_names=["Normal", "Anomaly"],
            zero_division=0
        )
    )

    print(f"Accuracy: {accuracy * 100:.2f}%")

    print("\nFeature Importance:")

    importance = pd.Series(
        model.feature_importances_,
        index=FEATURES
    ).sort_values(ascending=False)

    print(importance)

    os.makedirs(
        os.path.dirname(MODEL_PATH),
        exist_ok=True
    )

    joblib.dump(model, MODEL_PATH)

    metrics = {
        "accuracy": float(accuracy),
        "normal_precision": float(report["Normal"]["precision"]),
        "normal_recall": float(report["Normal"]["recall"]),
        "anomaly_precision": float(report["Anomaly"]["precision"]),
        "anomaly_recall": float(report["Anomaly"]["recall"]),
        "anomaly_f1": float(report["Anomaly"]["f1-score"]),
        "confusion_matrix": matrix.tolist(),
        "features": FEATURES
    }

    with open(METRICS_PATH, "w") as file:
        json.dump(metrics, file, indent=4)

    print("\nModel saved:", MODEL_PATH)
    print("Metrics saved:", METRICS_PATH)


if __name__ == "__main__":
    train_model()
