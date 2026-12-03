import os
import sys
import pytest
from datetime import datetime

# Set isolated test database
os.environ["EVVERSE_DATABASE_URL"] = "sqlite:///:memory:"

from database.connection import engine, Base, SessionLocal
from database.models import (
    SimulationSession,
    TelemetryRecord,
    AIPredictionRecord,
    OptimizerRecord,
    DiagnosticEvent
)
from database.repository import SimulationRepository


@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    yield session
    session.close()
    Base.metadata.drop_all(bind=engine)


def test_database_initialization(db_session):
    assert engine is not None
    # Verify tables exist
    tables = Base.metadata.tables.keys()
    assert "simulation_sessions" in tables
    assert "telemetry_records" in tables
    assert "ai_prediction_records" in tables
    assert "optimizer_records" in tables
    assert "diagnostic_events" in tables


def test_session_lifecycle(db_session):
    # Create session
    session = SimulationRepository.create_session(
        db_session,
        driving_profile="CITY",
        driver_style="ECO",
        starting_soc=92.0,
        starting_soh=100.0
    )
    assert session.id is not None
    assert session.status == "RUNNING"
    assert session.driving_profile == "CITY"
    assert session.starting_soc == 92.0

    # Save telemetry
    t_data = {
        "speed_kmh": 45.0,
        "acceleration": 0.5,
        "battery_soc": 91.5,
        "battery_soh": 100.0,
        "battery_voltage": 395.0,
        "battery_current": 25.0,
        "battery_power_kw": 9.8,
        "battery_temperature": 26.0,
        "motor_temperature": 30.0,
        "motor_power_kw": 9.2,
        "motor_rpm": 3200.0,
        "distance_km": 1.25,
        "energy_consumed_kwh": 0.18,
        "road_slope": 0.0
    }
    rec = SimulationRepository.save_telemetry_batch(db_session, session.id, t_data, "CITY", "ECO")
    assert rec.id is not None
    assert rec.session_id == session.id
    assert rec.speed == 45.0

    # Finalize session
    finalized = SimulationRepository.finalize_session(
        db_session,
        session.id,
        status="COMPLETED",
        final_telemetry={"battery_soc": 91.5, "battery_soh": 100.0, "distance_km": 1.25, "time": 100.0, "energy_consumed_kwh": 0.18}
    )
    assert finalized.status == "COMPLETED"
    assert finalized.total_distance_km == 1.25
    assert finalized.average_speed_kmh == 45.0
    assert finalized.maximum_speed_kmh == 45.0


def test_predictions_and_optimizer_persistence(db_session):
    session = SimulationRepository.create_session(db_session)

    # Save prediction
    pred = SimulationRepository.save_prediction(
        db_session,
        session.id,
        driving_profile="HIGHWAY",
        driver_style="SPORT",
        predicted_energy=18.5,
        estimated_range=340.0
    )
    assert pred.id is not None
    assert pred.predicted_energy_consumption == 18.5

    # Save optimizer result
    opt = SimulationRepository.save_optimizer_result(
        db_session,
        session.id,
        driving_profile="HIGHWAY",
        baseline_style="SPORT",
        recommended_style="ECO",
        energy_consumption=16.4,
        estimated_range=385.0,
        energy_savings=2.1,
        improvement_pct=11.35,
        safety_status="NORMAL",
        reason="Switching from SPORT to ECO saves 2.1 kWh/100km"
    )
    assert opt.id is not None
    assert opt.recommended_driver_style == "ECO"
    assert opt.energy_savings == 2.1


def test_diagnostic_deduplication(db_session):
    session = SimulationRepository.create_session(db_session)

    # Save event 1
    e1 = SimulationRepository.save_diagnostic_event(
        db_session,
        session.id,
        anomaly_detected=True,
        anomaly_type="BATTERY_HIGH_TEMPERATURE",
        severity="WARNING",
        probability=85.0,
        description="Temp above 45C"
    )
    assert e1.id is not None

    # Save identical event immediately -> should deduplicate
    e2 = SimulationRepository.save_diagnostic_event(
        db_session,
        session.id,
        anomaly_detected=True,
        anomaly_type="BATTERY_HIGH_TEMPERATURE",
        severity="WARNING",
        probability=86.0,
        description="Temp above 45C"
    )
    assert e1.id == e2.id
