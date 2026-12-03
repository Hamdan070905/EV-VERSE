import asyncio
from contextlib import asynccontextmanager
from dataclasses import asdict
from datetime import datetime
import os
import sys
import time
from typing import List, Optional, Dict, Any

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, Query, Depends, Response
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

# Ensure backend root is on sys.path
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from simulation.engine import EVSimulationEngine
from diagnostics.fault_detector import EVFaultDetector
from ai.predict_ev import predict_ev
from ai.optimizer import optimize_performance
from analytics.services import (
    compute_session_analytics,
    compare_sessions,
    evaluate_ai_predictions,
    get_analytics_overview,
    get_energy_trends,
    get_thermal_analysis
)
from analytics.report_generator import generate_session_pdf

from database.connection import get_db, SessionLocal
from database import init_db
from database.models import (
    SimulationSession,
    TelemetryRecord,
    AIPredictionRecord,
    OptimizerRecord,
    DiagnosticEvent
)
from database.repository import SimulationRepository


# ==========================================
# SIMULATION STATE
# ==========================================

engine = EVSimulationEngine()

simulation_running = False
latest_telemetry = None
active_session_id: int | None = None

driving_controls = {
    "acceleration": 0.5,
    "road_slope": 0.0,
    "brake": 0.0
}

simulation_lock = asyncio.Lock()


# ==========================================
# AI SUBSYSTEM STATE
# ==========================================

ai_available = False
fault_detector: EVFaultDetector | None = None
latest_ai_telemetry: dict = {
    "available": False,
    "estimated_range_km": None,
    "predicted_energy_kwh_per_100km": None,
    "usable_battery_energy_kwh": None,
    "range_status": "AI initializing",
    "is_anomaly": False,
    "ai_prediction": "NORMAL",
    "anomaly_probability": 0.0,
    "overall_status": "NORMAL",
    "fault_count": 0,
    "faults": [],
    "battery_soh": 100.0,
    "battery_soh_source": "physics_based_estimate"
}


# ==========================================
# API REQUEST MODELS
# ==========================================

class DrivingControls(BaseModel):
    acceleration: float = Field(default=0.5, ge=0.0, le=1.0)
    road_slope: float = Field(default=0.0, ge=-0.3, le=0.3)
    brake: float = Field(default=0.0, ge=0.0, le=1.0)


class ScenarioPredictionRequest(BaseModel):
    driving_profile: str = Field(default="CITY")
    driver_style: str = Field(default="NORMAL")
    road_slope: float = Field(default=0.0, ge=-0.3, le=0.3)
    battery_soc: float = Field(default=90.0, ge=0.0, le=100.0)


class OptimizeRequest(BaseModel):
    driving_profile: str = Field(default="CITY")
    current_driver_style: str = Field(default="NORMAL")
    road_slope: float = Field(default=0.0, ge=-0.3, le=0.3)
    battery_soc: float | None = Field(default=None, ge=0.0, le=100.0)
    battery_temperature: float | None = Field(default=None, ge=-20.0, le=150.0)


# ==========================================
# AI INFERENCE PIPELINE
# ==========================================

def evaluate_ai_intelligence(raw_telemetry: dict, force_anomaly_check: bool = False) -> dict:
    global latest_ai_telemetry, active_session_id

    if not ai_available or raw_telemetry is None:
        return latest_ai_telemetry.copy()

    try:
        # Determine driving style and profile from current controls & speed
        driver_style = "SPORT" if driving_controls["acceleration"] > 0.75 else ("ECO" if driving_controls["acceleration"] < 0.3 else "NORMAL")
        driving_profile = "UPHILL" if driving_controls["road_slope"] > 0.05 else ("DOWNHILL" if driving_controls["road_slope"] < -0.05 else ("HIGHWAY" if raw_telemetry.get("speed_kmh", 0) > 80 else "CITY"))

        # 1. AI Energy and Range Prediction
        pred = predict_ev(
            vehicle_mass=engine.config.vehicle_mass,
            drag_coefficient=engine.config.drag_coefficient,
            frontal_area=engine.config.frontal_area,
            rolling_resistance=engine.config.rolling_resistance,
            battery_capacity=engine.config.battery_capacity,
            battery_soc=raw_telemetry.get("battery_soc", 90.0),
            battery_soh=raw_telemetry.get("battery_soh", 100.0),
            battery_temperature=raw_telemetry.get("battery_temperature", 25.0),
            ambient_temperature=engine.config.ambient_temperature,
            road_slope=driving_controls["road_slope"],
            driver_style=driver_style,
            driving_profile=driving_profile
        )

        # 2. Periodic Anomaly Detection (~300ms)
        anomaly_res = None
        if fault_detector is not None and force_anomaly_check:
            detector_input = {
                "battery_temperature": raw_telemetry.get("battery_temperature", 25.0),
                "battery_voltage": raw_telemetry.get("battery_voltage", 395.0),
                "battery_current": raw_telemetry.get("battery_current", 0.0),
                "motor_power_kw": raw_telemetry.get("motor_power_kw", 0.0),
                "battery_soc": raw_telemetry.get("battery_soc", 90.0),
                "battery_power_kw": raw_telemetry.get("battery_power_kw", 0.0)
            }
            anomaly_res = fault_detector.analyze(detector_input)

            # Persist meaningful diagnostic events if active session exists
            if anomaly_res and anomaly_res.get("is_anomaly") and anomaly_res.get("faults"):
                try:
                    db = SessionLocal()
                    try:
                        for f in anomaly_res["faults"]:
                            SimulationRepository.save_diagnostic_event(
                                db=db,
                                session_id=active_session_id,
                                anomaly_detected=True,
                                anomaly_type=f.get("type"),
                                severity=f.get("severity", "WARNING"),
                                probability=anomaly_res.get("anomaly_probability", 0.0),
                                description=f.get("message")
                            )
                    finally:
                        db.close()
                except Exception as db_err:
                    print(f"[DB] Diagnostic event persistence error: {db_err}")

        is_anomaly = anomaly_res["is_anomaly"] if anomaly_res else latest_ai_telemetry.get("is_anomaly", False)
        ai_prediction = anomaly_res["ai_prediction"] if anomaly_res else latest_ai_telemetry.get("ai_prediction", "NORMAL")
        anomaly_probability = anomaly_res["anomaly_probability"] if anomaly_res else latest_ai_telemetry.get("anomaly_probability", 0.0)
        overall_status = anomaly_res["overall_status"] if anomaly_res else latest_ai_telemetry.get("overall_status", "NORMAL")
        fault_count = anomaly_res["fault_count"] if anomaly_res else latest_ai_telemetry.get("fault_count", 0)
        faults = anomaly_res["faults"] if anomaly_res else latest_ai_telemetry.get("faults", [])

        ai_payload = {
            "available": True,
            "estimated_range_km": pred.get("estimated_range_km"),
            "predicted_energy_kwh_per_100km": pred.get("predicted_energy_kwh_per_100km"),
            "usable_battery_energy_kwh": pred.get("usable_battery_energy_kwh"),
            "range_status": pred.get("range_status"),
            "is_anomaly": is_anomaly,
            "ai_prediction": ai_prediction,
            "anomaly_probability": anomaly_probability,
            "overall_status": overall_status,
            "fault_count": fault_count,
            "faults": faults,
            "battery_soh": raw_telemetry.get("battery_soh", 100.0),
            "battery_soh_source": "physics_based_estimate"
        }

        latest_ai_telemetry = ai_payload
        return ai_payload

    except Exception as err:
        print(f"AI inference error: {err}")
        return latest_ai_telemetry.copy()


# ==========================================
# BACKGROUND SIMULATION LOOP
# ==========================================

async def simulation_loop():
    global latest_telemetry, simulation_running, active_session_id

    last_anomaly_check = 0.0
    last_db_telemetry_save = 0.0

    while True:
        if simulation_running:
            try:
                async with simulation_lock:
                    step_telemetry = engine.step(
                        acceleration=driving_controls["acceleration"],
                        road_slope=driving_controls["road_slope"],
                        brake=driving_controls["brake"]
                    )

                # Periodic anomaly check every 300ms
                current_time = time.monotonic()
                should_check_anomaly = (current_time - last_anomaly_check) >= 0.3
                if should_check_anomaly:
                    last_anomaly_check = current_time

                # Compute AI intelligence without blocking physics
                ai_info = evaluate_ai_intelligence(step_telemetry, force_anomaly_check=should_check_anomaly)
                step_telemetry["ai"] = ai_info

                latest_telemetry = step_telemetry

                # Task 3: Controlled persistence (~1 second)
                if active_session_id and (current_time - last_db_telemetry_save) >= 1.0:
                    last_db_telemetry_save = current_time
                    try:
                        db = SessionLocal()
                        try:
                            profile = "UPHILL" if driving_controls["road_slope"] > 0.05 else ("DOWNHILL" if driving_controls["road_slope"] < -0.05 else ("HIGHWAY" if step_telemetry.get("speed_kmh", 0) > 80 else "CITY"))
                            style = "SPORT" if driving_controls["acceleration"] > 0.75 else ("ECO" if driving_controls["acceleration"] < 0.3 else "NORMAL")
                            SimulationRepository.save_telemetry_batch(
                                db=db,
                                session_id=active_session_id,
                                telemetry_data=step_telemetry,
                                driving_profile=profile,
                                driver_style=style
                            )
                        finally:
                            db.close()
                    except Exception as db_err:
                        print(f"[DB] Telemetry save error: {db_err}")

                await asyncio.sleep(engine.config.time_step)

            except Exception as error:
                simulation_running = False
                print(f"Simulation error: {error}")
                await asyncio.sleep(0.5)
        else:
            await asyncio.sleep(0.1)


# ==========================================
# APPLICATION LIFECYCLE
# ==========================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    global fault_detector, ai_available, active_session_id

    print("\n[EVVERSE] Initializing Database & AI Intelligence Pipeline...")
    init_db()

    # Clean up any lingering RUNNING sessions on startup (interrupted session recovery)
    try:
        db = SessionLocal()
        try:
            lingering = db.query(SimulationSession).filter(SimulationSession.status == "RUNNING").all()
            for s in lingering:
                s.status = "INTERRUPTED"
                s.end_time = datetime.now()
            if lingering:
                db.commit()
                print(f"[EVVERSE DB] Interrupted session recovery: marked {len(lingering)} session(s) as INTERRUPTED.")
        finally:
            db.close()
    except Exception as err:
        print(f"[EVVERSE DB] Session recovery error: {err}")

    try:
        fault_detector = EVFaultDetector()
        ai_available = True
        print("[EVVERSE] AI Models (energy, range, anomaly) successfully loaded.")
    except Exception as err:
        ai_available = False
        print(f"[EVVERSE] Warning: Anomaly model initialization failed: {err}")

    latest_ai_telemetry["available"] = ai_available

    simulation_task = asyncio.create_task(simulation_loop())

    yield

    simulation_task.cancel()
    try:
        await simulation_task
    except asyncio.CancelledError:
        pass

    # Clean shutdown: finalize any active session
    if active_session_id:
        try:
            db = SessionLocal()
            try:
                SimulationRepository.finalize_session(
                    db=db,
                    session_id=active_session_id,
                    status="STOPPED",
                    final_telemetry=latest_telemetry
                )
            finally:
                db.close()
        except Exception as e:
            print(f"[EVVERSE DB] Shutdown finalization error: {e}")


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="EVVERSE API",
    description="AI-Powered Electric Vehicle Digital Twin and Performance Simulation System",
    version="1.0.0",
    lifespan=lifespan
)


# ==========================================
# CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ==========================================
# BASIC ENDPOINTS
# ==========================================

@app.get("/")
def home():
    return {
        "project": "EVVERSE",
        "message": "EVVERSE API is running",
        "version": "1.0.0",
        "ai_enabled": ai_available,
        "database": "SQLite (evverse.db)"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "api": "online",
        "simulation": "running" if simulation_running else "stopped",
        "ai_available": ai_available,
        "active_session_id": active_session_id
    }


@app.get("/api/config")
def get_configuration():
    return asdict(engine.config)


# ==========================================
# SIMULATION CONTROL ENDPOINTS
# ==========================================

@app.post("/api/simulation/start")
def start_simulation():
    global simulation_running, active_session_id

    # Create new database session if none active
    if not active_session_id:
        try:
            db = SessionLocal()
            try:
                profile = "UPHILL" if driving_controls["road_slope"] > 0.05 else ("DOWNHILL" if driving_controls["road_slope"] < -0.05 else "CITY")
                style = "SPORT" if driving_controls["acceleration"] > 0.75 else ("ECO" if driving_controls["acceleration"] < 0.3 else "NORMAL")
                new_session = SimulationRepository.create_session(
                    db=db,
                    driving_profile=profile,
                    driver_style=style,
                    starting_soc=engine.battery.soc,
                    starting_soh=engine.battery.soh
                )
                active_session_id = new_session.id
                print(f"[EVVERSE DB] Started new session #{active_session_id} ({new_session.session_uuid})")
            finally:
                db.close()
        except Exception as err:
            print(f"[EVVERSE DB] Session creation error: {err}")

    simulation_running = True
    return {
        "success": True,
        "message": "EV simulation started",
        "session_id": active_session_id
    }


@app.post("/api/simulation/stop")
def stop_simulation():
    global simulation_running, active_session_id

    simulation_running = False

    if active_session_id:
        try:
            db = SessionLocal()
            try:
                SimulationRepository.finalize_session(
                    db=db,
                    session_id=active_session_id,
                    status="STOPPED",
                    final_telemetry=latest_telemetry
                )
                print(f"[EVVERSE DB] Finalized session #{active_session_id} as STOPPED")
            finally:
                db.close()
        except Exception as err:
            print(f"[EVVERSE DB] Session finalization error: {err}")
        active_session_id = None

    return {
        "success": True,
        "message": "EV simulation stopped",
        "session_id": active_session_id
    }


@app.post("/api/simulation/reset")
async def reset_simulation():
    global engine, simulation_running, latest_telemetry, latest_ai_telemetry, active_session_id

    async with simulation_lock:
        simulation_running = False

        if active_session_id:
            try:
                db = SessionLocal()
                try:
                    SimulationRepository.finalize_session(
                        db=db,
                        session_id=active_session_id,
                        status="COMPLETED",
                        final_telemetry=latest_telemetry
                    )
                    print(f"[EVVERSE DB] Finalized session #{active_session_id} on reset as COMPLETED")
                finally:
                    db.close()
            except Exception as err:
                print(f"[EVVERSE DB] Reset finalization error: {err}")
            active_session_id = None

        engine = EVSimulationEngine()
        latest_telemetry = None

        driving_controls.update({
            "acceleration": 0.5,
            "road_slope": 0.0,
            "brake": 0.0
        })

        latest_ai_telemetry = {
            "available": ai_available,
            "estimated_range_km": None,
            "predicted_energy_kwh_per_100km": None,
            "usable_battery_energy_kwh": None,
            "range_status": "Ready",
            "is_anomaly": False,
            "ai_prediction": "NORMAL",
            "anomaly_probability": 0.0,
            "overall_status": "NORMAL",
            "fault_count": 0,
            "faults": [],
            "battery_soh": 100.0,
            "battery_soh_source": "physics_based_estimate"
        }

    return {
        "success": True,
        "message": "EV simulation reset"
    }


@app.post("/api/simulation/controls")
def update_controls(controls: DrivingControls):
    driving_controls.update(controls.model_dump())
    return {
        "success": True,
        "message": "Driving controls updated",
        "controls": driving_controls
    }


@app.get("/api/simulation/status")
def simulation_status():
    return {
        "running": simulation_running,
        "session_id": active_session_id,
        "controls": driving_controls,
        "telemetry": latest_telemetry
    }


# ==========================================
# AI PREDICTION & OPTIMIZER REST API
# ==========================================

@app.post("/api/ai/predict")
def predict_scenario(params: ScenarioPredictionRequest):
    if not ai_available:
        raise HTTPException(status_code=503, detail="AI models are not currently available")

    try:
        prediction = predict_ev(
            vehicle_mass=engine.config.vehicle_mass,
            drag_coefficient=engine.config.drag_coefficient,
            frontal_area=engine.config.frontal_area,
            rolling_resistance=engine.config.rolling_resistance,
            battery_capacity=engine.config.battery_capacity,
            battery_soc=params.battery_soc,
            battery_soh=engine.battery.soh,
            battery_temperature=engine.battery.temperature,
            ambient_temperature=engine.config.ambient_temperature,
            road_slope=params.road_slope,
            driver_style=params.driver_style,
            driving_profile=params.driving_profile
        )

        # Persist prediction record
        try:
            db = SessionLocal()
            try:
                SimulationRepository.save_prediction(
                    db=db,
                    session_id=active_session_id,
                    driving_profile=params.driving_profile,
                    driver_style=params.driver_style,
                    predicted_energy=prediction.get("predicted_energy_kwh_per_100km"),
                    estimated_range=prediction.get("estimated_range_km")
                )
            finally:
                db.close()
        except Exception as e:
            print(f"[DB] Prediction save error: {e}")

        return {
            "success": True,
            "parameters": params.model_dump(),
            "prediction": prediction
        }
    except Exception as err:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(err)}")


@app.get("/api/ai/diagnostics")
def get_ai_diagnostics():
    return {
        "ai_available": ai_available,
        "session_id": active_session_id,
        "diagnostics": latest_ai_telemetry
    }


@app.post("/api/ai/optimize")
def optimize_driving_strategy(params: OptimizeRequest):
    if not ai_available:
        raise HTTPException(status_code=503, detail="AI models are not currently available")

    try:
        live_soc = (
            latest_telemetry.get("battery_soc")
            if latest_telemetry and "battery_soc" in latest_telemetry
            else engine.battery.soc
        )
        live_temp = (
            latest_telemetry.get("battery_temperature")
            if latest_telemetry and "battery_temperature" in latest_telemetry
            else engine.battery.temperature
        )
        live_soh = (
            latest_telemetry.get("battery_soh")
            if latest_telemetry and "battery_soh" in latest_telemetry
            else engine.battery.soh
        )

        battery_state = {
            "soc": params.battery_soc if params.battery_soc is not None else live_soc,
            "soh": live_soh,
            "temperature": params.battery_temperature if params.battery_temperature is not None else live_temp
        }

        active_diagnostics = latest_ai_telemetry or {}

        result = optimize_performance(
            vehicle_config=engine.config,
            battery_state=battery_state,
            driving_profile=params.driving_profile,
            current_driver_style=params.current_driver_style,
            road_slope=params.road_slope,
            fault_diagnostics=active_diagnostics
        )

        # Persist optimizer record
        try:
            db = SessionLocal()
            try:
                SimulationRepository.save_optimizer_result(
                    db=db,
                    session_id=active_session_id,
                    driving_profile=params.driving_profile,
                    baseline_style=params.current_driver_style,
                    recommended_style=result.get("recommended_driver_style", "ECO"),
                    energy_consumption=result.get("predicted_energy_consumption"),
                    estimated_range=result.get("estimated_range"),
                    energy_savings=result.get("energy_savings_kwh_per_100km", 0.0),
                    improvement_pct=result.get("improvement_percentage", 0.0),
                    safety_status=result.get("safety_status", "NORMAL"),
                    reason=result.get("recommendation_reason")
                )
            finally:
                db.close()
        except Exception as e:
            print(f"[DB] Optimizer record save error: {e}")

        return {
            "success": True,
            "parameters": params.model_dump(),
            "telemetry_context": {
                "live_soc": battery_state["soc"],
                "live_temperature": battery_state["temperature"],
                "live_soh": battery_state["soh"],
                "active_faults_count": active_diagnostics.get("fault_count", 0)
            },
            **result
        }
    except Exception as err:
        raise HTTPException(status_code=500, detail=f"Optimization error: {str(err)}")


# ==========================================
# DIAGNOSTIC INJECTION TEST ENDPOINT
# ==========================================

class DiagnosticInjectRequest(BaseModel):
    battery_temperature: float | None = None
    battery_voltage: float | None = None
    battery_current: float | None = None
    motor_power_kw: float | None = None


@app.post("/api/diagnostics/inject")
def inject_diagnostic_fault(params: DiagnosticInjectRequest):
    """
    Controlled diagnostic test endpoint to test fault detection and persistence
    without modifying underlying simulation engine physics or AI models.
    """
    global latest_ai_telemetry

    if fault_detector is None:
        raise HTTPException(status_code=503, detail="Fault detector is not initialized")

    test_input = {
        "battery_temperature": params.battery_temperature if params.battery_temperature is not None else (latest_telemetry.get("battery_temperature", 25.0) if latest_telemetry else 25.0),
        "battery_voltage": params.battery_voltage if params.battery_voltage is not None else (latest_telemetry.get("battery_voltage", 395.0) if latest_telemetry else 395.0),
        "battery_current": params.battery_current if params.battery_current is not None else (latest_telemetry.get("battery_current", 0.0) if latest_telemetry else 0.0),
        "motor_power_kw": params.motor_power_kw if params.motor_power_kw is not None else (latest_telemetry.get("motor_power_kw", 0.0) if latest_telemetry else 0.0),
        "battery_soc": latest_telemetry.get("battery_soc", 90.0) if latest_telemetry else 90.0,
        "battery_power_kw": latest_telemetry.get("battery_power_kw", 0.0) if latest_telemetry else 0.0
    }

    res = fault_detector.analyze(test_input)

    # Persist the diagnostic event
    saved_events = []
    if res.get("is_anomaly") and res.get("faults"):
        try:
            db = SessionLocal()
            try:
                for f in res["faults"]:
                    evt = SimulationRepository.save_diagnostic_event(
                        db=db,
                        session_id=active_session_id,
                        anomaly_detected=True,
                        anomaly_type=f.get("type"),
                        severity=f.get("severity", "WARNING"),
                        probability=res.get("anomaly_probability", 0.0),
                        description=f.get("message")
                    )
                    saved_events.append({
                        "id": evt.id,
                        "session_id": evt.session_id,
                        "type": evt.anomaly_type,
                        "severity": evt.severity
                    })
            finally:
                db.close()
        except Exception as db_err:
            print(f"[DB] Diagnostic event persistence error: {db_err}")

    # Update active AI diagnostics state
    latest_ai_telemetry.update({
        "is_anomaly": res["is_anomaly"],
        "ai_prediction": res["ai_prediction"],
        "anomaly_probability": res["anomaly_probability"],
        "overall_status": res["overall_status"],
        "fault_count": res["fault_count"],
        "faults": res["faults"]
    })

    return {
        "success": True,
        "active_session_id": active_session_id,
        "analysis": res,
        "persisted_events": saved_events
    }


# ==========================================
# PHASE 5: SIMULATION HISTORY REST ENDPOINTS
# ==========================================

@app.get("/api/history/sessions")
def list_history_sessions(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    total, items = SimulationRepository.list_sessions(db, limit=limit, offset=offset)
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "sessions": [
            {
                "id": s.id,
                "session_uuid": s.session_uuid,
                "start_time": s.start_time.isoformat() if s.start_time else None,
                "end_time": s.end_time.isoformat() if s.end_time else None,
                "status": s.status,
                "driving_profile": s.driving_profile,
                "driver_style": s.driver_style,
                "total_duration_seconds": s.total_duration_seconds,
                "total_distance_km": s.total_distance_km,
                "starting_soc": s.starting_soc,
                "ending_soc": s.ending_soc,
                "starting_soh": s.starting_soh,
                "ending_soh": s.ending_soh,
                "average_speed_kmh": s.average_speed_kmh,
                "maximum_speed_kmh": s.maximum_speed_kmh,
                "total_energy_consumed_kwh": s.total_energy_consumed_kwh,
                "total_regenerated_energy_kwh": s.total_regenerated_energy_kwh,
            }
            for s in items
        ]
    }


@app.get("/api/history/sessions/{session_id}")
def get_session_summary(session_id: int, db: Session = Depends(get_db)):
    session = SimulationRepository.get_session_by_id(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail=f"Simulation session #{session_id} not found")

    return {
        "id": session.id,
        "session_uuid": session.session_uuid,
        "start_time": session.start_time.isoformat() if session.start_time else None,
        "end_time": session.end_time.isoformat() if session.end_time else None,
        "status": session.status,
        "driving_profile": session.driving_profile,
        "driver_style": session.driver_style,
        "total_duration_seconds": session.total_duration_seconds,
        "total_distance_km": session.total_distance_km,
        "starting_soc": session.starting_soc,
        "ending_soc": session.ending_soc,
        "starting_soh": session.starting_soh,
        "ending_soh": session.ending_soh,
        "average_speed_kmh": session.average_speed_kmh,
        "maximum_speed_kmh": session.maximum_speed_kmh,
        "total_energy_consumed_kwh": session.total_energy_consumed_kwh,
        "total_regenerated_energy_kwh": session.total_regenerated_energy_kwh
    }


@app.get("/api/history/sessions/{session_id}/telemetry")
def get_session_telemetry(
    session_id: int,
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    session = SimulationRepository.get_session_by_id(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail=f"Simulation session #{session_id} not found")

    total = db.query(func.count(TelemetryRecord.id)).filter(TelemetryRecord.session_id == session_id).scalar()
    records = db.query(TelemetryRecord).filter(
        TelemetryRecord.session_id == session_id
    ).order_by(TelemetryRecord.timestamp.asc()).offset(offset).limit(limit).all()

    return {
        "session_id": session_id,
        "total_records": total,
        "limit": limit,
        "offset": offset,
        "records": [
            {
                "id": r.id,
                "timestamp": r.timestamp.isoformat() if r.timestamp else None,
                "speed": r.speed,
                "acceleration": r.acceleration,
                "battery_soc": r.battery_soc,
                "battery_soh": r.battery_soh,
                "battery_voltage": r.battery_voltage,
                "battery_current": r.battery_current,
                "battery_power_kw": r.battery_power_kw,
                "battery_temperature": r.battery_temperature,
                "motor_temperature": r.motor_temperature,
                "motor_power_kw": r.motor_power_kw,
                "motor_rpm": r.motor_rpm,
                "distance_km": r.distance_km,
                "energy_consumed_kwh": r.energy_consumed_kwh,
                "regenerative_energy_kwh": r.regenerative_energy_kwh,
                "road_slope": r.road_slope,
                "driving_profile": r.driving_profile,
                "driver_style": r.driver_style
            }
            for r in records
        ]
    }


@app.get("/api/history/sessions/{session_id}/predictions")
def get_session_predictions(session_id: int, db: Session = Depends(get_db)):
    session = SimulationRepository.get_session_by_id(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail=f"Simulation session #{session_id} not found")

    predictions = db.query(AIPredictionRecord).filter(
        AIPredictionRecord.session_id == session_id
    ).order_by(AIPredictionRecord.timestamp.asc()).all()

    return {
        "session_id": session_id,
        "count": len(predictions),
        "predictions": [
            {
                "id": p.id,
                "timestamp": p.timestamp.isoformat() if p.timestamp else None,
                "driving_profile": p.driving_profile,
                "driver_style": p.driver_style,
                "predicted_energy_consumption": p.predicted_energy_consumption,
                "estimated_range": p.estimated_range,
                "prediction_source": p.prediction_source
            }
            for p in predictions
        ]
    }


@app.get("/api/history/sessions/{session_id}/optimizer")
def get_session_optimizer_records(session_id: int, db: Session = Depends(get_db)):
    session = SimulationRepository.get_session_by_id(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail=f"Simulation session #{session_id} not found")

    records = db.query(OptimizerRecord).filter(
        OptimizerRecord.session_id == session_id
    ).order_by(OptimizerRecord.timestamp.asc()).all()

    return {
        "session_id": session_id,
        "count": len(records),
        "recommendations": [
            {
                "id": o.id,
                "timestamp": o.timestamp.isoformat() if o.timestamp else None,
                "driving_profile": o.driving_profile,
                "baseline_driver_style": o.baseline_driver_style,
                "recommended_driver_style": o.recommended_driver_style,
                "predicted_energy_consumption": o.predicted_energy_consumption,
                "estimated_range": o.estimated_range,
                "energy_savings": o.energy_savings,
                "improvement_percentage": o.improvement_percentage,
                "safety_status": o.safety_status,
                "recommendation_reason": o.recommendation_reason
            }
            for o in records
        ]
    }


@app.get("/api/history/sessions/{session_id}/diagnostics")
def get_session_diagnostic_events(session_id: int, db: Session = Depends(get_db)):
    session = SimulationRepository.get_session_by_id(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail=f"Simulation session #{session_id} not found")

    events = db.query(DiagnosticEvent).filter(
        DiagnosticEvent.session_id == session_id
    ).order_by(DiagnosticEvent.timestamp.asc()).all()

    return {
        "session_id": session_id,
        "count": len(events),
        "events": [
            {
                "id": d.id,
                "timestamp": d.timestamp.isoformat() if d.timestamp else None,
                "anomaly_detected": d.anomaly_detected,
                "anomaly_type": d.anomaly_type,
                "severity": d.severity,
                "probability": d.probability,
                "description": d.description
            }
            for d in events
        ]
    }


@app.get("/api/database/stats")
def get_database_statistics(db: Session = Depends(get_db)):
    total_sessions = db.query(func.count(SimulationSession.id)).scalar()
    total_telemetry = db.query(func.count(TelemetryRecord.id)).scalar()
    total_predictions = db.query(func.count(AIPredictionRecord.id)).scalar()
    total_optimizer = db.query(func.count(OptimizerRecord.id)).scalar()
    total_diagnostics = db.query(func.count(DiagnosticEvent.id)).scalar()

    active_session = SimulationRepository.get_active_session(db)

    return {
        "status": "connected",
        "database_type": "SQLite",
        "database_file": "backend/data/evverse.db",
        "total_saved_sessions": total_sessions,
        "active_session_id": active_session.id if active_session else None,
        "table_record_counts": {
            "simulation_sessions": total_sessions,
            "telemetry_records": total_telemetry,
            "ai_prediction_records": total_predictions,
            "optimizer_records": total_optimizer,
            "diagnostic_events": total_diagnostics
        }
    }


class CompareSessionsRequest(BaseModel):
    session_ids: List[int] = Field(..., min_items=2, description="List of session IDs to compare")


# ==========================================
# PHASE 6 — ADVANCED ANALYTICS & REPORTS
# ==========================================

@app.get("/api/analytics/overview")
def get_fleet_analytics_overview(db: Session = Depends(get_db)):
    """Returns aggregated high-level fleet statistics across all sessions."""
    return get_analytics_overview(db)


@app.get("/api/analytics/sessions/{session_id}")
def get_single_session_analytics(session_id: int, db: Session = Depends(get_db)):
    """Returns derived engineering performance metrics for a specific simulation session."""
    analytics = compute_session_analytics(db, session_id)
    if not analytics:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
    return analytics


@app.post("/api/analytics/compare")
def compare_multiple_sessions(request: CompareSessionsRequest, db: Session = Depends(get_db)):
    """Compares multiple sessions with side-by-side matrices and comparability warnings."""
    result = compare_sessions(db, request.session_ids)
    if "error" in result and not result.get("sessions"):
        raise HTTPException(status_code=400, detail=result["error"])
    return result


@app.get("/api/analytics/energy-trends")
def get_session_energy_trends(session_id: Optional[int] = Query(None), db: Session = Depends(get_db)):
    """Returns time-series curves of speed, power, energy, and SOC for graphical plotting."""
    return get_energy_trends(db, session_id)


@app.get("/api/analytics/thermal-analysis/{session_id}")
def get_session_thermal_profile(session_id: int, db: Session = Depends(get_db)):
    """Returns thermal headroom, heating curves, and peak temperature breakdown."""
    return get_thermal_analysis(db, session_id)


@app.get("/api/analytics/ai-evaluation/{session_id}")
def get_session_ai_evaluation(session_id: int, db: Session = Depends(get_db)):
    """Evaluates session AI predictions against recorded physical energy outcomes."""
    return evaluate_ai_predictions(db, session_id)


@app.get("/api/reports/sessions/{session_id}/pdf")
def export_session_pdf_report(session_id: int, db: Session = Depends(get_db)):
    """Generates and streams a formal engineering PDF report with embedded charts."""
    analytics = compute_session_analytics(db, session_id)
    if not analytics:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found")

    # Fetch telemetry samples for charts (up to 500 points)
    telemetry_records = (
        db.query(TelemetryRecord)
        .filter(TelemetryRecord.session_id == session_id)
        .order_by(TelemetryRecord.timestamp.asc())
        .limit(500)
        .all()
    )
    t0 = telemetry_records[0].timestamp if telemetry_records else None
    telemetry_samples = [
        {
            "relative_time_sec": (r.timestamp - t0).total_seconds() if (r.timestamp and t0) else 0.0,
            "speed_kmh": r.speed or 0.0,
            "battery_soc": r.battery_soc or 90.0,
            "battery_power_kw": r.battery_power_kw or 0.0,
            "battery_temperature": r.battery_temperature or 25.0,
            "motor_temperature": r.motor_temperature or 25.0
        }
        for r in telemetry_records
    ]

    # Fetch diagnostic events
    events = (
        db.query(DiagnosticEvent)
        .filter(DiagnosticEvent.session_id == session_id)
        .order_by(DiagnosticEvent.timestamp.desc())
        .limit(10)
        .all()
    )
    diagnostic_events = [
        {
            "timestamp": e.timestamp.isoformat() if e.timestamp else None,
            "severity": e.severity,
            "fault_code": e.anomaly_type or "ANOMALY",
            "message": e.description or "Diagnostic anomaly logged"
        }
        for e in events
    ]

    try:
        pdf_bytes = generate_session_pdf(analytics, telemetry_samples, diagnostic_events)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate PDF report: {str(e)}")

    filename = f"EVVERSE_Session_{session_id}_Engineering_Report.pdf"
    import io
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )


# ==========================================
# LIVE WEBSOCKET TELEMETRY
# ==========================================

@app.websocket("/ws/telemetry")
async def telemetry_stream(websocket: WebSocket):
    await websocket.accept()

    try:
        while True:
            if latest_telemetry is not None:
                await websocket.send_json({
                    "type": "telemetry",
                    "running": simulation_running,
                    "session_id": active_session_id,
                    "data": latest_telemetry
                })
            else:
                await websocket.send_json({
                    "type": "status",
                    "running": simulation_running,
                    "session_id": active_session_id,
                    "message": "Waiting for simulation data"
                })

            await asyncio.sleep(0.1)

    except WebSocketDisconnect:
        pass
    except Exception as error:
        print(f"WebSocket error: {error}")
