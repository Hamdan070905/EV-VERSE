import os
import sys
import joblib
import pandas as pd


BACKEND_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.insert(0, BACKEND_DIR)

MODEL_DIR = os.path.join(BACKEND_DIR, "..", "models")
ENERGY_MODEL_PATH = os.path.join(MODEL_DIR, "energy_predictor.pkl")
RANGE_MODEL_PATH = os.path.join(MODEL_DIR, "range_predictor.pkl")

# Load trained models safely
energy_model = None
range_model = None

try:
    if os.path.exists(ENERGY_MODEL_PATH):
        energy_model = joblib.load(ENERGY_MODEL_PATH)
except Exception as err:
    print(f"Warning: Failed to load energy model: {err}")

try:
    if os.path.exists(RANGE_MODEL_PATH):
        range_model = joblib.load(RANGE_MODEL_PATH)
except Exception as err:
    print(f"Warning: Failed to load range model: {err}")


def predict_ev(
    vehicle_mass=1800,
    drag_coefficient=0.28,
    frontal_area=2.3,
    rolling_resistance=0.012,
    battery_capacity=75,
    battery_soc=90,
    battery_soh=100,
    battery_temperature=25,
    ambient_temperature=25,
    road_slope=0.0,
    driver_style="NORMAL",
    driving_profile="CITY"
):
    global energy_model, range_model

    if energy_model is None and os.path.exists(ENERGY_MODEL_PATH):
        try:
            energy_model = joblib.load(ENERGY_MODEL_PATH)
        except Exception:
            pass

    if range_model is None and os.path.exists(RANGE_MODEL_PATH):
        try:
            range_model = joblib.load(RANGE_MODEL_PATH)
        except Exception:
            pass

    # Prepare prediction input
    input_data = pd.DataFrame([{
        "vehicle_mass": float(vehicle_mass),
        "drag_coefficient": float(drag_coefficient),
        "frontal_area": float(frontal_area),
        "rolling_resistance": float(rolling_resistance),
        "battery_capacity": float(battery_capacity),
        "initial_battery_soc": float(battery_soc),
        "initial_battery_temperature": float(battery_temperature),
        "ambient_temperature": float(ambient_temperature),
        "road_slope": float(road_slope),
        "driver_style": str(driver_style).upper(),
        "driving_profile": str(driving_profile).upper()
    }])

    # Predict energy consumption
    if energy_model is not None:
        predicted_energy = float(energy_model.predict(input_data)[0])
    else:
        predicted_energy = 16.5  # Safe nominal fallback

    # Calculate usable battery energy
    usable_energy = (
        float(battery_capacity) *
        (float(battery_soh) / 100) *
        max(0.0, float(battery_soc) - 5.0) / 100
    )

    # Calculate estimated range
    if predicted_energy <= 0:
        estimated_range = None
        range_status = (
            "Range unavailable: predicted net energy "
            "consumption is zero or negative."
        )
    else:
        estimated_range = (
            usable_energy /
            (predicted_energy / 100)
        )
        range_status = "Range estimate available."

    return {
        "predicted_energy_kwh_per_100km": round(
            predicted_energy, 2
        ),
        "usable_battery_energy_kwh": round(
            usable_energy, 2
        ),
        "estimated_range_km": (
            round(estimated_range, 2)
            if estimated_range is not None
            else None
        ),
        "range_status": range_status
    }


if __name__ == "__main__":

    print("\n================================")
    print("EVVERSE AI PREDICTION ENGINE")
    print("================================")

    scenarios = [
        ("CITY", "NORMAL", 0.0),
        ("HIGHWAY", "NORMAL", 0.0),
        ("UPHILL", "NORMAL", 0.08),
        ("DOWNHILL", "NORMAL", -0.08)
    ]

    for profile, style, slope in scenarios:

        result = predict_ev(
            driving_profile=profile,
            driver_style=style,
            road_slope=slope
        )

        print("\nPROFILE:", profile)
        print("DRIVER:", style)

        for key, value in result.items():
            print(f"{key}: {value}")
