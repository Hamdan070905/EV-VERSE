import os
import sys

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from ai.predict_ev import predict_ev

VALID_STYLES = ["ECO", "NORMAL", "SPORT"]
VALID_PROFILES = ["CITY", "HIGHWAY", "UPHILL", "DOWNHILL"]


def optimize_performance(
    vehicle_config,
    battery_state,
    driving_profile="CITY",
    current_driver_style="NORMAL",
    road_slope=0.0,
    fault_diagnostics=None
):
    """
    Evaluates driving strategies (ECO, NORMAL, SPORT) under identical vehicle,
    environmental, and terrain conditions using the trained XGBoost model.
    Applies safety-critical boundaries before recommending aggressive modes.
    """
    profile = str(driving_profile).upper()
    if profile not in VALID_PROFILES:
        profile = "CITY"

    current_style = str(current_driver_style).upper()
    if current_style not in VALID_STYLES:
        current_style = "NORMAL"

    soc = float(battery_state.get("soc", 90.0))
    soh = float(battery_state.get("soh", 100.0))
    temperature = float(battery_state.get("temperature", 25.0))
    ambient_temp = float(getattr(vehicle_config, "ambient_temperature", 25.0))
    slope = float(road_slope)

    # 1. Run predictions for all 3 strategies under identical conditions
    strategies_results = {}
    for style in VALID_STYLES:
        pred = predict_ev(
            vehicle_mass=vehicle_config.vehicle_mass,
            drag_coefficient=vehicle_config.drag_coefficient,
            frontal_area=vehicle_config.frontal_area,
            rolling_resistance=vehicle_config.rolling_resistance,
            battery_capacity=vehicle_config.battery_capacity,
            battery_soc=soc,
            battery_soh=soh,
            battery_temperature=temperature,
            ambient_temperature=ambient_temp,
            road_slope=slope,
            driver_style=style,
            driving_profile=profile
        )
        strategies_results[style] = pred

    baseline_pred = strategies_results[current_style]
    baseline_energy = baseline_pred["predicted_energy_kwh_per_100km"]
    baseline_range = baseline_pred["estimated_range_km"]

    # 2. Check safety constraints
    safety_status = "NORMAL"
    safety_override = False
    safety_reason = None

    critical_faults = []
    warning_faults = []
    if fault_diagnostics and isinstance(fault_diagnostics, dict):
        faults_list = fault_diagnostics.get("faults", [])
        for f in faults_list:
            if f.get("severity") == "CRITICAL":
                critical_faults.append(f)
            elif f.get("severity") == "WARNING":
                warning_faults.append(f)

    # Check thermal cutoff
    cutoff_temp = getattr(vehicle_config, "battery_cutoff_temperature", 60.0)
    derating_temp = getattr(vehicle_config, "battery_derating_temperature", 45.0)

    if critical_faults or temperature >= cutoff_temp:
        safety_status = "CRITICAL"
        safety_override = True
        fault_names = ", ".join(f.get("type", "FAULT") for f in critical_faults) if critical_faults else "OVERHEATING"
        safety_reason = f"CRITICAL SAFETY LIMIT REACHED ({fault_names} / Temp: {temperature:.1f}°C). Aggressive throttle inhibited; minimum power draw enforced."
    elif warning_faults or temperature >= derating_temp or soc <= 15.0:
        safety_status = "WARNING"
        if soc <= 15.0:
            safety_override = True
            safety_reason = f"LOW BATTERY RESERVE ({soc:.1f}% SOC). ECO strategy required to maximize remaining distance to charger."
        elif temperature >= derating_temp:
            safety_override = True
            safety_reason = f"ELEVATED BATTERY TEMPERATURE ({temperature:.1f}°C). ECO strategy enforced to prevent thermal cutoff derating."
        else:
            safety_reason = "Powertrain operating with active warnings. Cautious energy usage recommended."

    # 3. Determine best strategy
    # Rank by energy efficiency (lowest consumption / highest regeneration)
    # If safety_override is active, SPORT is strictly disallowed; ECO is enforced
    if safety_override:
        recommended_style = "ECO"
        recommendation_reason = safety_reason
    else:
        # Find strategy with lowest predicted_energy_kwh_per_100km
        sorted_styles = sorted(
            VALID_STYLES,
            key=lambda s: strategies_results[s]["predicted_energy_kwh_per_100km"]
        )
        best_style = sorted_styles[0]
        recommended_style = best_style

        if recommended_style == current_style:
            recommendation_reason = f"Current strategy '{current_style}' is already optimal for {profile} driving conditions."
        else:
            diff = baseline_energy - strategies_results[recommended_style]["predicted_energy_kwh_per_100km"]
            recommendation_reason = (
                f"Switching from {current_style} to {recommended_style} saves approximately "
                f"{abs(diff):.2f} kWh/100km in {profile} conditions."
            )

    rec_pred = strategies_results[recommended_style]
    rec_energy = rec_pred["predicted_energy_kwh_per_100km"]
    rec_range = rec_pred["estimated_range_km"]

    # Calculate actual energy savings against baseline
    energy_savings = round(baseline_energy - rec_energy, 2)
    if baseline_energy > 0:
        improvement_pct = round((energy_savings / baseline_energy) * 100.0, 2)
    else:
        # Downhill regeneration case
        improvement_pct = 0.0

    # Format alternatives list
    alternatives = []
    for style in VALID_STYLES:
        p = strategies_results[style]
        e = p["predicted_energy_kwh_per_100km"]
        r = p["estimated_range_km"]
        savings = round(baseline_energy - e, 2)
        pct = round((savings / baseline_energy) * 100.0, 2) if baseline_energy > 0 else 0.0

        is_allowed = True
        restriction_note = None
        if safety_override and style == "SPORT":
            is_allowed = False
            restriction_note = "Restricted due to safety status"

        alternatives.append({
            "driver_style": style,
            "predicted_energy_kwh_per_100km": e,
            "estimated_range_km": r,
            "energy_savings_kwh_per_100km": savings,
            "improvement_percentage": pct,
            "is_recommended": (style == recommended_style),
            "is_allowed": is_allowed,
            "restriction_note": restriction_note
        })

    return {
        "recommended_driver_style": recommended_style,
        "baseline_driver_style": current_style,
        "predicted_energy_consumption": rec_energy,
        "estimated_range": rec_range,
        "energy_savings_kwh_per_100km": energy_savings,
        "improvement_percentage": improvement_pct,
        "alternatives": alternatives,
        "recommendation_reason": recommendation_reason,
        "safety_status": safety_status
    }
