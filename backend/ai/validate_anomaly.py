
import os
import sys
import random
import joblib
import pandas as pd

from sklearn.metrics import (
    confusion_matrix,
    classification_report,
    accuracy_score
)

BACKEND_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)
ROOT_DIR = os.path.dirname(BACKEND_DIR)

sys.path.insert(0, BACKEND_DIR)

from config import EVConfig
from simulation.engine import EVSimulationEngine
from simulation.drive_cycle import DriveCycleSimulator

MODEL_PATH = os.path.join(
    ROOT_DIR, "models", "anomaly_detector.pkl"
)

OUTPUT_PATH = os.path.join(
    ROOT_DIR, "data", "ev_anomaly_validation.csv"
)

FEATURES = [
    "battery_temperature",
    "battery_voltage",
    "battery_current",
    "motor_power_kw",
    "battery_soc",
    "battery_power_kw"
]

def generate_new_normal_data():

    records = []

    profiles = ["CITY", "HIGHWAY", "UPHILL", "DOWNHILL"]
    styles = ["ECO", "NORMAL", "SPORT"]

    random.seed(12345)

    print("\nGenerating 20 NEW validation simulations...")

    for simulation_id in range(20):

        config = EVConfig()

        # Randomize vehicle and battery conditions
        config.vehicle_mass = random.uniform(1500, 2200)
        config.drag_coefficient = random.uniform(0.22, 0.35)
        config.frontal_area = random.uniform(2.0, 2.7)
        config.rolling_resistance = random.uniform(0.009, 0.016)

        config.battery_capacity = random.uniform(60, 90)
        config.initial_soc = random.uniform(65, 95)
        config.initial_battery_temperature = random.uniform(20, 40)
        config.ambient_temperature = random.uniform(15, 35)

        engine = EVSimulationEngine(config)
        simulator = DriveCycleSimulator(engine)

        profile = random.choice(profiles)
        style = random.choice(styles)

        results = simulator.run(
            profile=profile,
            driver_style=style
        )

        sampled = random.sample(
            results,
            min(25, len(results))
        )

        for result in sampled:

            records.append({
                "battery_temperature": result["battery_temperature"],
                "battery_voltage": result["battery_voltage"],
                "battery_current": result["battery_current"],
                "motor_power_kw": result["motor_power_kw"],
                "battery_soc": result["battery_soc"],
                "battery_power_kw": result["battery_power_kw"],
                "anomaly_label": 0,
                "anomaly_type": "NORMAL"
            })

        print(
            f"Completed validation simulation "
            f"{simulation_id + 1}/20"
        )

    return records


def inject_new_faults(normal_records):

    abnormal_records = []

    fault_types = [
        "OVERHEATING",
        "LOW_VOLTAGE",
        "OVER_CURRENT",
        "MOTOR_OVERPOWER"
    ]

    for fault in fault_types:

        for _ in range(50):

            record = random.choice(normal_records).copy()

            if fault == "OVERHEATING":
                record["battery_temperature"] = random.uniform(65, 85)

            elif fault == "LOW_VOLTAGE":
                record["battery_voltage"] = random.uniform(280, 310)

            elif fault == "OVER_CURRENT":
                record["battery_current"] = random.uniform(550, 750)

            elif fault == "MOTOR_OVERPOWER":
                record["motor_power_kw"] = random.uniform(165, 220)

            record["anomaly_label"] = 1
            record["anomaly_type"] = fault

            abnormal_records.append(record)

    return abnormal_records


def validate():

    print("\n================================")
    print("EVVERSE INDEPENDENT VALIDATION")
    print("================================")

    model = joblib.load(MODEL_PATH)

    normal_records = generate_new_normal_data()

    abnormal_records = inject_new_faults(normal_records)

    validation_data = pd.DataFrame(
        normal_records + abnormal_records
    )

    validation_data = validation_data.sample(
        frac=1,
        random_state=42
    ).reset_index(drop=True)

    X = validation_data[FEATURES]
    y = validation_data["anomaly_label"]

    predictions = model.predict(X)

    print("\nValidation Dataset:")
    print("Normal records:", len(normal_records))
    print("Abnormal records:", len(abnormal_records))
    print("Total:", len(validation_data))

    print("\nConfusion Matrix:")
    print(confusion_matrix(y, predictions))

    print("\nClassification Report:")
    print(
        classification_report(
            y,
            predictions,
            target_names=["Normal", "Anomaly"],
            zero_division=0
        )
    )

    print(
        "\nValidation Accuracy:",
        round(accuracy_score(y, predictions) * 100, 2),
        "%"
    )

    validation_data["predicted_label"] = predictions

    print("\nFault-wise Detection Results:")

    for fault in [
        "OVERHEATING",
        "LOW_VOLTAGE",
        "OVER_CURRENT",
        "MOTOR_OVERPOWER"
    ]:

        fault_data = validation_data[
            validation_data["anomaly_type"] == fault
        ]

        detected = (
            fault_data["predicted_label"] == 1
        ).sum()

        total = len(fault_data)

        print(
            f"{fault}: {detected}/{total} detected"
        )

    validation_data.to_csv(
        OUTPUT_PATH,
        index=False
    )

    print("\nValidation dataset saved:", OUTPUT_PATH)


if __name__ == "__main__":
    validate()
