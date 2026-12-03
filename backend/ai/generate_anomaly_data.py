
import os
import sys
import random
import pandas as pd

BACKEND_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.insert(0, BACKEND_DIR)

from config import EVConfig
from simulation.engine import EVSimulationEngine
from simulation.drive_cycle import DriveCycleSimulator

random.seed(42)

FEATURES = [
    "battery_temperature",
    "battery_voltage",
    "battery_current",
    "motor_power_kw",
    "battery_soc",
    "battery_power_kw"
]

normal_records = []

print("\n================================")
print("EVVERSE IMPROVED ANOMALY DATA")
print("================================")

# Generate normal operating data from
# complete driving-cycle simulations.

for i in range(40):

    config = EVConfig()

    config.initial_soc = random.uniform(30, 95)
    config.initial_battery_temperature = random.uniform(20, 40)
    config.ambient_temperature = random.uniform(15, 35)

    ev = EVSimulationEngine(config)

    simulator = DriveCycleSimulator(ev)

    profile = random.choice([
        "CITY", "HIGHWAY", "UPHILL", "DOWNHILL"
    ])

    style = random.choice([
        "ECO", "NORMAL", "SPORT"
    ])

    results = simulator.run(
        profile=profile,
        driver_style=style
    )

    # Sample different moments of the drive cycle.
    sampled_results = random.sample(results, 25)

    for result in sampled_results:

        normal_records.append({
            "battery_temperature": result["battery_temperature"],
            "battery_voltage": result["battery_voltage"],
            "battery_current": result["battery_current"],
            "motor_power_kw": result["motor_power_kw"],
            "battery_soc": result["battery_soc"],
            "battery_power_kw": result["battery_power_kw"],
            "anomaly_label": 0,
            "anomaly_type": "NORMAL"
        })

    if (i + 1) % 10 == 0:
        print(f"Completed {i + 1}/40 normal simulations")


# Create controlled abnormal examples by modifying
# individual measurements from real normal samples.

abnormal_records = []

for i in range(200):

    record = random.choice(normal_records).copy()

    anomaly_type = [
        "OVERHEATING",
        "LOW_VOLTAGE",
        "OVER_CURRENT",
        "MOTOR_OVERPOWER"
    ][i % 4]

    if anomaly_type == "OVERHEATING":
        record["battery_temperature"] = random.uniform(65, 85)

    elif anomaly_type == "LOW_VOLTAGE":
        record["battery_voltage"] = random.uniform(280, 310)

    elif anomaly_type == "OVER_CURRENT":
        record["battery_current"] = random.uniform(550, 750)

    elif anomaly_type == "MOTOR_OVERPOWER":
        record["motor_power_kw"] = random.uniform(165, 220)

    record["anomaly_label"] = 1
    record["anomaly_type"] = anomaly_type

    abnormal_records.append(record)


df = pd.DataFrame(normal_records + abnormal_records)

output_path = os.path.join(
    BACKEND_DIR,
    "..",
    "data",
    "ev_anomaly_data.csv"
)

os.makedirs(os.path.dirname(output_path), exist_ok=True)

df.to_csv(output_path, index=False)

print("\n================================")
print("DATASET GENERATION COMPLETED")
print("================================")

print("Normal records:", len(normal_records))
print("Abnormal records:", len(abnormal_records))
print("Total records:", len(df))

print("\nAnomaly distribution:")
print(df["anomaly_type"].value_counts())

print("\nSaved:", output_path)
