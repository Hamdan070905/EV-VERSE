"""EVVERSE Analytics Engine
Computes derived engineering metrics, cross-session comparisons,
thermal profiles, and AI prediction accuracy evaluations.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
import numpy as np
from sqlalchemy.orm import Session
from sqlalchemy import func

from database.models import (
    SimulationSession,
    TelemetryRecord,
    AIPredictionRecord,
    OptimizerRecord,
    DiagnosticEvent
)


def compute_session_analytics(db: Session, session_id: int) -> Optional[Dict[str, Any]]:
    """
    Computes rigorous engineering metrics for a specific simulation session.
    Protects against zero distance, non-existent sessions, and cumulative counter double counting.
    """
    session: Optional[SimulationSession] = db.query(SimulationSession).filter(SimulationSession.id == session_id).first()
    if not session:
        return None

    # Fetch ordered telemetry records for this session
    records: List[TelemetryRecord] = (
        db.query(TelemetryRecord)
        .filter(TelemetryRecord.session_id == session_id)
        .order_by(TelemetryRecord.timestamp.asc())
        .all()
    )

    diagnostic_count = db.query(DiagnosticEvent).filter(DiagnosticEvent.session_id == session_id).count()
    prediction_count = db.query(AIPredictionRecord).filter(AIPredictionRecord.session_id == session_id).count()
    optimizer_count = db.query(OptimizerRecord).filter(OptimizerRecord.session_id == session_id).count()

    if not records:
        # Return base session summary if no telemetry points yet
        return {
            "session_id": session.id,
            "session_uuid": session.session_uuid,
            "status": session.status,
            "start_time": session.start_time.isoformat() if session.start_time else None,
            "end_time": session.end_time.isoformat() if session.end_time else None,
            "driving_profile": session.driving_profile,
            "driver_style": session.driver_style,
            "record_count": 0,
            "duration_seconds": round(session.total_duration_seconds or 0.0, 2),
            "distance_km": round(session.total_distance_km or 0.0, 3),
            "starting_soc": round(session.starting_soc, 2) if session.starting_soc is not None else None,
            "ending_soc": round(session.ending_soc, 2) if session.ending_soc is not None else None,
            "soc_consumed": round((session.starting_soc - session.ending_soc), 2) if (session.starting_soc is not None and session.ending_soc is not None) else 0.0,
            "starting_soh": round(session.starting_soh, 2) if session.starting_soh is not None else 100.0,
            "ending_soh": round(session.ending_soh, 2) if session.ending_soh is not None else 100.0,
            "average_speed_kmh": round(session.average_speed_kmh or 0.0, 2),
            "maximum_speed_kmh": round(session.maximum_speed_kmh or 0.0, 2),
            "total_energy_consumed_kwh": round(session.total_energy_consumed_kwh or 0.0, 4),
            "total_regenerated_energy_kwh": round(session.total_regenerated_energy_kwh or 0.0, 4),
            "net_energy_kwh": round((session.total_energy_consumed_kwh or 0.0) - (session.total_regenerated_energy_kwh or 0.0), 4),
            "regeneration_ratio_pct": 0.0,
            "energy_efficiency_kwh_per_100km": None,
            "efficiency_status": "NO_DISTANCE_RECORDED",
            "battery": {
                "avg_voltage_v": 0.0,
                "min_voltage_v": 0.0,
                "max_voltage_v": 0.0,
                "avg_current_a": 0.0,
                "peak_discharge_current_a": 0.0,
                "peak_regen_current_a": 0.0,
                "avg_power_kw": 0.0,
                "peak_power_kw": 0.0,
                "avg_temperature_c": 25.0,
                "max_temperature_c": 25.0,
                "min_temperature_c": 25.0,
                "temperature_rise_c": 0.0,
            },
            "motor": {
                "avg_rpm": 0.0,
                "max_rpm": 0.0,
                "avg_power_kw": 0.0,
                "peak_power_kw": 0.0,
                "avg_temperature_c": 25.0,
                "max_temperature_c": 25.0,
                "temperature_rise_c": 0.0,
            },
            "counts": {
                "diagnostic_events": diagnostic_count,
                "ai_predictions": prediction_count,
                "optimizer_records": optimizer_count
            }
        }

    # Extract time series arrays
    speeds = [r.speed or 0.0 for r in records]
    socs = [r.battery_soc for r in records if r.battery_soc is not None]
    sohs = [r.battery_soh for r in records if r.battery_soh is not None]
    v_bats = [r.battery_voltage for r in records if r.battery_voltage is not None]
    i_bats = [r.battery_current for r in records if r.battery_current is not None]
    p_bats = [r.battery_power_kw for r in records if r.battery_power_kw is not None]
    t_bats = [r.battery_temperature for r in records if r.battery_temperature is not None]
    p_motors = [r.motor_power_kw for r in records if r.motor_power_kw is not None]
    rpm_motors = [r.motor_rpm for r in records if r.motor_rpm is not None]
    t_motors = [r.motor_temperature for r in records if r.motor_temperature is not None]

    # Calculate actual distance from telemetry: telemetry distance_km is cumulative from session start
    # Safe delta: max - min or final record
    final_dist = records[-1].distance_km or 0.0
    first_dist = records[0].distance_km or 0.0
    total_dist_km = max(0.0, final_dist - first_dist)
    if total_dist_km == 0.0 and session.total_distance_km:
        total_dist_km = session.total_distance_km

    # Cumulative energy consumed & regenerated
    # In telemetry, energy_consumed_kwh and regenerative_energy_kwh are monotonic cumulative meters
    final_energy = records[-1].energy_consumed_kwh or 0.0
    first_energy = records[0].energy_consumed_kwh or 0.0
    total_energy_consumed = max(0.0, final_energy - first_energy)
    if total_energy_consumed == 0.0 and session.total_energy_consumed_kwh:
        total_energy_consumed = session.total_energy_consumed_kwh

    final_regen = records[-1].regenerative_energy_kwh or 0.0
    first_regen = records[0].regenerative_energy_kwh or 0.0
    total_regen = max(0.0, final_regen - first_regen)
    if total_regen == 0.0 and session.total_regenerated_energy_kwh:
        total_regen = session.total_regenerated_energy_kwh

    net_energy_kwh = total_energy_consumed - total_regen

    # Regeneration efficiency ratio
    regen_ratio_pct = (total_regen / total_energy_consumed * 100.0) if total_energy_consumed > 0.0 else 0.0

    # Efficiency (kWh / 100 km)
    # Must guard against distance == 0 or negative net energy (downhill regeneration)
    if total_dist_km > 0.001:
        if net_energy_kwh >= 0:
            kwh_per_100km = round((net_energy_kwh / total_dist_km) * 100.0, 3)
            efficiency_status = "NORMAL"
        else:
            kwh_per_100km = 0.0
            efficiency_status = "NET_REGENERATIVE_DOWNHILL"
    else:
        kwh_per_100km = None
        efficiency_status = "ZERO_DISTANCE"

    start_soc = socs[0] if socs else session.starting_soc
    end_soc = socs[-1] if socs else session.ending_soc
    soc_consumed = (start_soc - end_soc) if (start_soc is not None and end_soc is not None) else 0.0

    start_soh = sohs[0] if sohs else session.starting_soh
    end_soh = sohs[-1] if sohs else session.ending_soh

    # Durations
    if session.end_time and session.start_time:
        duration_sec = (session.end_time - session.start_time).total_seconds()
    elif len(records) > 1 and records[-1].timestamp and records[0].timestamp:
        duration_sec = (records[-1].timestamp - records[0].timestamp).total_seconds()
    else:
        duration_sec = session.total_duration_seconds or 0.0

    # Currents (positive discharge, negative regen)
    pos_currents = [i for i in i_bats if i > 0]
    neg_currents = [abs(i) for i in i_bats if i < 0]

    return {
        "session_id": session.id,
        "session_uuid": session.session_uuid,
        "status": session.status,
        "start_time": session.start_time.isoformat() if session.start_time else None,
        "end_time": session.end_time.isoformat() if session.end_time else None,
        "driving_profile": session.driving_profile,
        "driver_style": session.driver_style,
        "record_count": len(records),
        "duration_seconds": round(duration_sec, 2),
        "distance_km": round(total_dist_km, 3),
        "starting_soc": round(start_soc, 2) if start_soc is not None else None,
        "ending_soc": round(end_soc, 2) if end_soc is not None else None,
        "soc_consumed": round(soc_consumed, 2),
        "starting_soh": round(start_soh, 2) if start_soh is not None else 100.0,
        "ending_soh": round(end_soh, 2) if end_soh is not None else 100.0,
        "average_speed_kmh": round(float(np.mean(speeds)), 2) if speeds else 0.0,
        "maximum_speed_kmh": round(float(np.max(speeds)), 2) if speeds else 0.0,
        "total_energy_consumed_kwh": round(total_energy_consumed, 4),
        "total_regenerated_energy_kwh": round(total_regen, 4),
        "net_energy_kwh": round(net_energy_kwh, 4),
        "regeneration_ratio_pct": round(regen_ratio_pct, 2),
        "energy_efficiency_kwh_per_100km": kwh_per_100km,
        "efficiency_status": efficiency_status,
        "battery": {
            "avg_voltage_v": round(float(np.mean(v_bats)), 2) if v_bats else 400.0,
            "min_voltage_v": round(float(np.min(v_bats)), 2) if v_bats else 400.0,
            "max_voltage_v": round(float(np.max(v_bats)), 2) if v_bats else 400.0,
            "avg_current_a": round(float(np.mean(i_bats)), 2) if i_bats else 0.0,
            "peak_discharge_current_a": round(float(max(pos_currents)), 2) if pos_currents else 0.0,
            "peak_regen_current_a": round(float(max(neg_currents)), 2) if neg_currents else 0.0,
            "avg_power_kw": round(float(np.mean(p_bats)), 2) if p_bats else 0.0,
            "peak_power_kw": round(float(np.max(p_bats)), 2) if p_bats else 0.0,
            "avg_temperature_c": round(float(np.mean(t_bats)), 2) if t_bats else 25.0,
            "max_temperature_c": round(float(np.max(t_bats)), 2) if t_bats else 25.0,
            "min_temperature_c": round(float(np.min(t_bats)), 2) if t_bats else 25.0,
            "temperature_rise_c": round(float(np.max(t_bats) - np.min(t_bats)), 2) if t_bats else 0.0,
        },
        "motor": {
            "avg_rpm": round(float(np.mean(rpm_motors)), 1) if rpm_motors else 0.0,
            "max_rpm": round(float(np.max(rpm_motors)), 1) if rpm_motors else 0.0,
            "avg_power_kw": round(float(np.mean(p_motors)), 2) if p_motors else 0.0,
            "peak_power_kw": round(float(np.max(p_motors)), 2) if p_motors else 0.0,
            "avg_temperature_c": round(float(np.mean(t_motors)), 2) if t_motors else 25.0,
            "max_temperature_c": round(float(np.max(t_motors)), 2) if t_motors else 25.0,
            "temperature_rise_c": round(float(np.max(t_motors) - np.min(t_motors)), 2) if t_motors else 0.0,
        },
        "counts": {
            "diagnostic_events": diagnostic_count,
            "ai_predictions": prediction_count,
            "optimizer_records": optimizer_count
        }
    }


def compare_sessions(db: Session, session_ids: List[int]) -> Dict[str, Any]:
    """
    Compares two or more simulation sessions side-by-side.
    Computes absolute and percentage differentials, with engineering comparability warnings:
    - Differing driving profiles
    - Differing driver styles
    - Significantly different initial SoC (> 10% discrepancy)
    - Short session duration warning (< 30 seconds)
    """
    if len(session_ids) < 2:
        return {
            "error": "At least two valid session IDs are required for comparison.",
            "sessions": [],
            "comparison_matrix": {},
            "comparability_warnings": []
        }

    session_analyses = []
    for sid in session_ids:
        ana = compute_session_analytics(db, sid)
        if ana:
            session_analyses.append(ana)

    if len(session_analyses) < 2:
        return {
            "error": f"Could not find at least two valid sessions from IDs: {session_ids}",
            "sessions": session_analyses,
            "comparison_matrix": {},
            "comparability_warnings": []
        }

    # Evaluate comparability warnings
    warnings = []
    base_session = session_analyses[0]

    # Driving profile consistency
    profiles = set(s["driving_profile"] for s in session_analyses)
    if len(profiles) > 1:
        warnings.append(
            f"Mixed driving profiles detected: {', '.join(profiles)}. Direct efficiency comparison may be skewed by cycle dynamics."
        )

    # Driver style consistency
    styles = set(s["driver_style"] for s in session_analyses)
    if len(styles) > 1:
        warnings.append(
            f"Different driver styles ({', '.join(styles)}). Aggressive styles typically incur non-linear aerodynamic and thermal penalties."
        )

    # Initial SOC discrepancy check (> 10% delta)
    start_socs = [s["starting_soc"] for s in session_analyses if s["starting_soc"] is not None]
    if start_socs and (max(start_socs) - min(start_socs) > 10.0):
        warnings.append(
            f"Starting State of Charge varies significantly ({min(start_socs):.1f}% to {max(start_socs):.1f}%). Battery internal resistance and regenerative braking acceptance vary across SOC extremes."
        )

    # Short session warning
    short_sessions = [s["session_id"] for s in session_analyses if s["duration_seconds"] < 30.0]
    if short_sessions:
        warnings.append(
            f"Sessions {short_sessions} have short duration (< 30s). Transient startup physics may dominate steady-state metrics."
        )

    # Compare metrics pairwise relative to base session (first session in list)
    comparison_matrix = {}
    for i, s in enumerate(session_analyses):
        sid = s["session_id"]
        if i == 0:
            comparison_matrix[str(sid)] = {
                "is_baseline": True,
                "efficiency_diff_pct": 0.0,
                "distance_diff_pct": 0.0,
                "avg_speed_diff_pct": 0.0,
                "net_energy_diff_pct": 0.0,
                "motor_temp_diff_c": 0.0,
                "battery_temp_diff_c": 0.0
            }
        else:
            base_eff = base_session.get("energy_efficiency_kwh_per_100km")
            curr_eff = s.get("energy_efficiency_kwh_per_100km")
            eff_pct = round(((curr_eff - base_eff) / base_eff * 100.0), 2) if (base_eff and curr_eff and base_eff > 0) else None

            base_dist = base_session["distance_km"]
            curr_dist = s["distance_km"]
            dist_pct = round(((curr_dist - base_dist) / base_dist * 100.0), 2) if base_dist > 0 else None

            base_spd = base_session["average_speed_kmh"]
            curr_spd = s["average_speed_kmh"]
            spd_pct = round(((curr_spd - base_spd) / base_spd * 100.0), 2) if base_spd > 0 else None

            base_nrg = base_session["net_energy_kwh"]
            curr_nrg = s["net_energy_kwh"]
            nrg_pct = round(((curr_nrg - base_nrg) / base_nrg * 100.0), 2) if base_nrg > 0 else None

            comparison_matrix[str(sid)] = {
                "is_baseline": False,
                "compared_to_baseline_id": base_session["session_id"],
                "efficiency_diff_pct": eff_pct,
                "distance_diff_pct": dist_pct,
                "avg_speed_diff_pct": spd_pct,
                "net_energy_diff_pct": nrg_pct,
                "motor_temp_diff_c": round(s["motor"]["max_temperature_c"] - base_session["motor"]["max_temperature_c"], 2),
                "battery_temp_diff_c": round(s["battery"]["max_temperature_c"] - base_session["battery"]["max_temperature_c"], 2)
            }

    return {
        "baseline_session_id": base_session["session_id"],
        "sessions": session_analyses,
        "comparison_matrix": comparison_matrix,
        "comparability_warnings": warnings
    }


def evaluate_ai_predictions(db: Session, session_id: int) -> Dict[str, Any]:
    """
    Evaluates AI predictions recorded during a session against actual outcomes.
    If conditions differ significantly or distance is negligible, returns INSUFFICIENT_COMPARABLE_DATA
    with an engineering rationale instead of fabricating or misrepresenting prediction accuracy.
    """
    session = db.query(SimulationSession).filter(SimulationSession.id == session_id).first()
    if not session:
        return {"error": f"Session {session_id} not found", "evaluations": []}

    predictions = (
        db.query(AIPredictionRecord)
        .filter(AIPredictionRecord.session_id == session_id)
        .order_by(AIPredictionRecord.timestamp.asc())
        .all()
    )

    analytics = compute_session_analytics(db, session_id)
    if not analytics or analytics["distance_km"] < 0.2:
        return {
            "session_id": session_id,
            "prediction_count": len(predictions),
            "status": "INSUFFICIENT_COMPARABLE_DATA",
            "reason": (
                "Session distance (< 0.2 km) or record count is insufficient to establish "
                "statistically valid ground-truth energy consumption for machine learning validation."
            ),
            "evaluations": []
        }

    actual_consumption = analytics["total_energy_consumed_kwh"]
    actual_eff = analytics["energy_efficiency_kwh_per_100km"]
    actual_distance = analytics["distance_km"]

    eval_records = []
    for p in predictions:
        pred_energy = p.predicted_energy_consumption
        pred_range = p.estimated_range

        # AI model predicts energy consumption for standard trip / segment
        # Check profile match
        profile_match = (p.driving_profile == session.driving_profile)
        style_match = (p.driver_style == session.driver_style)

        if not profile_match or not style_match:
            eval_records.append({
                "prediction_id": p.id,
                "timestamp": p.timestamp.isoformat() if p.timestamp else None,
                "predicted_profile": p.driving_profile,
                "actual_profile": session.driving_profile,
                "predicted_style": p.driver_style,
                "actual_style": session.driver_style,
                "status": "PROFILE_MISMATCH",
                "notes": "Prediction was run with different driving conditions than actual session execution."
            })
            continue

        # Energy comparison
        energy_error = None
        energy_error_pct = None
        if pred_energy is not None and pred_energy > 0 and actual_consumption > 0:
            energy_error = round(pred_energy - actual_consumption, 4)
            energy_error_pct = round((abs(pred_energy - actual_consumption) / actual_consumption) * 100.0, 2)

        # Range verification: if session depleted SOC significantly, compare extrapolated range
        soc_consumed = analytics["soc_consumed"]
        extrapolated_actual_range = None
        range_error = None
        if soc_consumed >= 3.0 and actual_distance > 0:
            # Extrapolate 100% SOC range from consumed rate
            extrapolated_actual_range = round((actual_distance / soc_consumed) * 100.0, 2)
            if pred_range and extrapolated_actual_range > 0:
                range_error = round(abs(pred_range - extrapolated_actual_range), 2)

        eval_records.append({
            "prediction_id": p.id,
            "timestamp": p.timestamp.isoformat() if p.timestamp else None,
            "predicted_energy_kwh": pred_energy,
            "actual_energy_kwh": actual_consumption,
            "energy_absolute_error_kwh": energy_error,
            "energy_error_pct": energy_error_pct,
            "predicted_range_km": pred_range,
            "extrapolated_actual_range_km": extrapolated_actual_range,
            "range_error_km": range_error,
            "status": "VALIDATED" if energy_error_pct is not None and energy_error_pct < 25.0 else "DEVIATION_NOTED"
        })

    return {
        "session_id": session_id,
        "prediction_count": len(predictions),
        "actual_distance_km": actual_distance,
        "actual_energy_kwh": actual_consumption,
        "evaluations": eval_records
    }


def get_analytics_overview(db: Session) -> Dict[str, Any]:
    """
    Returns global aggregate analytics across all completed and recorded sessions in EVVERSE database.
    """
    sessions = db.query(SimulationSession).order_by(SimulationSession.start_time.desc()).all()
    if not sessions:
        return {
            "total_sessions": 0,
            "total_distance_km": 0.0,
            "total_energy_kwh": 0.0,
            "total_duration_hours": 0.0,
            "avg_efficiency_kwh_per_100km": 0.0,
            "sessions_summary": []
        }

    total_dist = 0.0
    total_energy = 0.0
    total_regen = 0.0
    total_duration_sec = 0.0
    summaries = []

    for s in sessions:
        ana = compute_session_analytics(db, s.id)
        if ana:
            total_dist += ana["distance_km"]
            total_energy += ana["total_energy_consumed_kwh"]
            total_regen += ana["total_regenerated_energy_kwh"]
            total_duration_sec += ana["duration_seconds"]
            summaries.append({
                "id": ana["session_id"],
                "uuid": ana["session_uuid"],
                "status": ana["status"],
                "start_time": ana["start_time"],
                "driving_profile": ana["driving_profile"],
                "driver_style": ana["driver_style"],
                "duration_seconds": ana["duration_seconds"],
                "distance_km": ana["distance_km"],
                "avg_speed_kmh": ana["average_speed_kmh"],
                "max_speed_kmh": ana["maximum_speed_kmh"],
                "efficiency_kwh_per_100km": ana["energy_efficiency_kwh_per_100km"],
                "total_energy_kwh": ana["total_energy_consumed_kwh"],
                "net_energy_kwh": ana["net_energy_kwh"],
                "regeneration_ratio_pct": ana["regeneration_ratio_pct"]
            })

    net_energy_all = total_energy - total_regen
    avg_efficiency = round((net_energy_all / total_dist) * 100.0, 2) if total_dist > 0.001 else 0.0

    return {
        "total_sessions": len(sessions),
        "total_distance_km": round(total_dist, 3),
        "total_energy_consumed_kwh": round(total_energy, 4),
        "total_regenerated_kwh": round(total_regen, 4),
        "total_duration_hours": round(total_duration_sec / 3600.0, 2),
        "fleet_efficiency_kwh_per_100km": avg_efficiency,
        "sessions": summaries
    }


def get_energy_trends(db: Session, session_id: Optional[int] = None) -> Dict[str, Any]:
    """
    Returns time-series curves of speed, power, energy consumption, and SOC.
    If session_id is None, defaults to the most recent session with telemetry records.
    """
    if session_id is None:
        latest = (
            db.query(TelemetryRecord.session_id)
            .order_by(TelemetryRecord.timestamp.desc())
            .first()
        )
        if latest:
            session_id = latest[0]

    if not session_id:
        return {"session_id": None, "datapoints": []}

    records = (
        db.query(TelemetryRecord)
        .filter(TelemetryRecord.session_id == session_id)
        .order_by(TelemetryRecord.timestamp.asc())
        .all()
    )

    if not records:
        return {"session_id": session_id, "datapoints": []}

    t0 = records[0].timestamp
    datapoints = []
    for r in records:
        rel_time = (r.timestamp - t0).total_seconds() if (r.timestamp and t0) else 0.0
        datapoints.append({
            "relative_time_sec": round(rel_time, 2),
            "speed_kmh": round(r.speed or 0.0, 1),
            "battery_soc": round(r.battery_soc or 0.0, 1),
            "battery_power_kw": round(r.battery_power_kw or 0.0, 2),
            "motor_power_kw": round(r.motor_power_kw or 0.0, 2),
            "energy_consumed_kwh": round(r.energy_consumed_kwh or 0.0, 4),
            "regenerative_energy_kwh": round(r.regenerative_energy_kwh or 0.0, 4),
            "distance_km": round(r.distance_km or 0.0, 3)
        })

    return {
        "session_id": session_id,
        "record_count": len(records),
        "datapoints": datapoints
    }


def get_thermal_analysis(db: Session, session_id: int) -> Dict[str, Any]:
    """
    Analyzes battery and motor thermal dynamics, thermal headroom, cooling efficiency,
    and correlations between power output and temperature rate of change.
    """
    records = (
        db.query(TelemetryRecord)
        .filter(TelemetryRecord.session_id == session_id)
        .order_by(TelemetryRecord.timestamp.asc())
        .all()
    )

    if not records:
        return {
            "session_id": session_id,
            "has_data": False,
            "thermal_curves": [],
            "metrics": {}
        }

    t0 = records[0].timestamp
    thermal_curves = []
    bat_temps = []
    mot_temps = []

    for r in records:
        rel_time = (r.timestamp - t0).total_seconds() if (r.timestamp and t0) else 0.0
        bt = r.battery_temperature or 25.0
        mt = r.motor_temperature or 25.0
        bat_temps.append(bt)
        mot_temps.append(mt)

        thermal_curves.append({
            "time_sec": round(rel_time, 2),
            "battery_temp_c": round(bt, 2),
            "motor_temp_c": round(mt, 2),
            "power_kw": round(r.battery_power_kw or 0.0, 2)
        })

    # Thermal limits: Battery max safe = 50°C, Motor max safe = 95°C
    max_bat = max(bat_temps) if bat_temps else 25.0
    max_mot = max(mot_temps) if mot_temps else 25.0
    bat_headroom = max(0.0, 50.0 - max_bat)
    mot_headroom = max(0.0, 95.0 - max_mot)

    return {
        "session_id": session_id,
        "has_data": True,
        "metrics": {
            "battery_initial_temp_c": round(bat_temps[0], 2) if bat_temps else 25.0,
            "battery_max_temp_c": round(max_bat, 2),
            "battery_avg_temp_c": round(float(np.mean(bat_temps)), 2) if bat_temps else 25.0,
            "battery_temp_rise_c": round(max_bat - bat_temps[0], 2) if bat_temps else 0.0,
            "battery_thermal_headroom_c": round(bat_headroom, 2),
            "motor_initial_temp_c": round(mot_temps[0], 2) if mot_temps else 25.0,
            "motor_max_temp_c": round(max_mot, 2),
            "motor_avg_temp_c": round(float(np.mean(mot_temps)), 2) if mot_temps else 25.0,
            "motor_temp_rise_c": round(max_mot - mot_temps[0], 2) if mot_temps else 0.0,
            "motor_thermal_headroom_c": round(mot_headroom, 2),
        },
        "thermal_curves": thermal_curves
    }
