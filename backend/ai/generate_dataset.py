
import os
import sys
import random
import pandas as pd

# Add the backend directory to Python's import path
BACKEND_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.insert(0, BACKEND_DIR)

from config import EVConfig
from simulation.engine import EVSimulationEngine
from simulation.drive_cycle import DriveCycleSimulator


random.seed(42)

OUTPUT_DIR = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "..",
    "data"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)

profiles = ["CITY", "HIGHWAY", "UPHILL", "DOWNHILL"]
styles = ["ECO", "NORMAL", "SPORT"]

records = []

TOTAL_SIMULATIONS = 400

print("\n========================================")
print("EVVERSE AI DATASET GENERATOR")
print("========================================")

for index in range(TOTAL_SIMULATIONS):

    config = EVConfig()

    # Randomized vehicle specifications
    config.vehicle_mass = random.uniform(1600, 2400)
    config.drag_coefficient = random.uniform(0.22, 0.34)
    config.frontal_area = random.uniform(2.0, 2.7)
    config.rolling_resistance = random.uniform(0.009, 0.015)

    # Randomized battery specifications
    config.battery_capacity = random.uniform(60, 100)
    config.initial_soc = random.uniform(65, 100)
    initial_battery_soc = config.initial_soc

    # Randomized environmental conditions
    config.ambient_temperature = random.uniform(5, 40)
    config.initial_battery_temperature = random.uniform(15, 38)
    initial_battery_temperature = config.initial_battery_temperature

    profile = random.choice(profiles)
    style = random.choice(styles)

    ev = EVSimulationEngine(config)
    simulator = DriveCycleSimulator(ev)

    results = simulator.run(
        profile=profile,
        driver_style=style
    )

    final = results[-1]

    distance = ev.distance / 1000

    energy_consumed = (
        config.battery_capacity *
        config.initial_soc / 100
        - ev.battery.energy_remaining
    )

    if distance <= 0.1:
        continue

    # Net energy consumption per 100 km.
    energy_per_100km = (
        energy_consumed / distance
    ) * 100

    # Calculate estimated range only when net
    # energy consumption is positive.
    if energy_per_100km > 0.1:

        usable_energy = (
            config.battery_capacity *
            (initial_battery_soc - config.min_soc) / 100
        )

        estimated_range = (
            usable_energy /
            (energy_per_100km / 100)
        )

    else:
        estimated_range = None

    average_speed = (
        ev.distance / max(ev.time, 0.001)
    ) * 3.6

    peak_speed = max(
        item["speed_kmh"] for item in results
    )

    regenerative_energy = sum(
        max(0, -item["battery_power_kw"])
        * config.time_step / 3600
        for item in results
    )

    record = {
        "vehicle_mass": config.vehicle_mass,
        "drag_coefficient": config.drag_coefficient,
        "frontal_area": config.frontal_area,
        "rolling_resistance": config.rolling_resistance,
        "battery_capacity": config.battery_capacity,
        "battery_soc": ev.battery.soc,
        "battery_temperature": ev.battery.temperature,
        "battery_soh": ev.battery.soh,
        "ambient_temperature": config.ambient_temperature,
        "average_speed": average_speed,
        "peak_speed": peak_speed,
        "distance_km": distance,
        "road_slope": DriveCycleSimulator.TERRAIN_SLOPES[profile],
        "driver_style": style,
        "driving_profile": profile,
        "energy_consumption_per_100km": energy_per_100km,
        "estimated_range_km": estimated_range,
        "regenerated_energy_kwh": regenerative_energy,
        "initial_battery_soc": initial_battery_soc,
        "initial_battery_temperature": initial_battery_temperature,
    }

    records.append(record)

    if (index + 1) % 25 == 0:
        print(
            f"Completed {index + 1}/{TOTAL_SIMULATIONS} simulations"
        )


df = pd.DataFrame(records)

output_path = os.path.join(
    OUTPUT_DIR,
    "ev_training_data.csv"
)

df.to_csv(output_path, index=False)

print("\n========================================")
print("DATASET GENERATION COMPLETED")
print("========================================")

print("Total records:", len(df))
print("Dataset shape:", df.shape)
print("Profiles:", df["driving_profile"].nunique())
print("Driver styles:", df["driver_style"].nunique())

print("\nEnergy consumption statistics:")
print(df["energy_consumption_per_100km"].describe())

print("\nDataset saved to:")
print(os.path.abspath(output_path))
