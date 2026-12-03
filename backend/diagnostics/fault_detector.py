
import os
import joblib
import pandas as pd


BACKEND_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

ROOT_DIR = os.path.dirname(BACKEND_DIR)

MODEL_PATH = os.path.join(
    ROOT_DIR,
    "models",
    "anomaly_detector.pkl"
)

FEATURES = [
    "battery_temperature",
    "battery_voltage",
    "battery_current",
    "motor_power_kw",
    "battery_soc",
    "battery_power_kw"
]


class EVFaultDetector:

    def __init__(self):

        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(
                f"Anomaly model not found: {MODEL_PATH}"
            )

        self.model = joblib.load(MODEL_PATH)

    def identify_fault(self, telemetry):

        temperature = telemetry["battery_temperature"]
        voltage = telemetry["battery_voltage"]
        current = telemetry["battery_current"]
        motor_power = telemetry["motor_power_kw"]

        faults = []

        if temperature >= 60:
            faults.append({
                "type": "BATTERY_OVERHEATING",
                "severity": "CRITICAL",
                "message": "Battery temperature has reached the cutoff threshold."
            })

        elif temperature >= 45:
            faults.append({
                "type": "BATTERY_HIGH_TEMPERATURE",
                "severity": "WARNING",
                "message": "Battery temperature is above the derating threshold."
            })

        if voltage < 310:
            faults.append({
                "type": "LOW_BATTERY_VOLTAGE",
                "severity": "CRITICAL",
                "message": "Battery voltage is critically low."
            })

        if abs(current) > 500:
            faults.append({
                "type": "BATTERY_OVERCURRENT",
                "severity": "CRITICAL",
                "message": "Battery current exceeds the configured safety limit."
            })

        if abs(motor_power) > 160:
            faults.append({
                "type": "MOTOR_OVERPOWER",
                "severity": "CRITICAL",
                "message": "Motor power exceeds the configured operating limit."
            })

        return faults

    def analyze(self, telemetry):

        missing = [
            feature for feature in FEATURES
            if feature not in telemetry
        ]

        if missing:
            raise ValueError(
                f"Missing telemetry fields: {missing}"
            )

        input_data = pd.DataFrame(
            [[telemetry[feature] for feature in FEATURES]],
            columns=FEATURES
        )

        prediction = int(self.model.predict(input_data)[0])

        probabilities = self.model.predict_proba(input_data)[0]

        anomaly_index = list(self.model.classes_).index(1)

        anomaly_probability = float(
            probabilities[anomaly_index]
        )

        faults = self.identify_fault(telemetry)

        # Combine AI detection and safety rules.
        is_anomaly = prediction == 1 or len(faults) > 0

        if is_anomaly and not faults:
            faults.append({
                "type": "UNKNOWN_ANOMALY",
                "severity": "WARNING",
                "message": "AI detected unusual EV behaviour. Further inspection is required."
            })

        if any(fault["severity"] == "CRITICAL" for fault in faults):
            overall_severity = "CRITICAL"
        elif faults:
            overall_severity = "WARNING"
        else:
            overall_severity = "NORMAL"

        return {
            "is_anomaly": is_anomaly,
            "ai_prediction": "ANOMALY" if prediction == 1 else "NORMAL",
            "anomaly_probability": round(
                anomaly_probability * 100, 2
            ),
            "overall_status": overall_severity,
            "fault_count": len(faults),
            "faults": faults
        }
