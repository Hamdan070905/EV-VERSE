"""Unit and Integration Tests for Phase 6 Analytics and Reports
Uses an in-memory SQLite database to ensure tests are isolated, deterministic, and fast.
"""
import io
import pytest
from datetime import datetime, timezone, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.models import (
    Base,
    SimulationSession,
    TelemetryRecord,
    AIPredictionRecord,
    DiagnosticEvent
)
from analytics.services import (
    compute_session_analytics,
    compare_sessions,
    evaluate_ai_predictions,
    get_analytics_overview,
    get_energy_trends,
    get_thermal_analysis
)
from analytics.report_generator import generate_session_pdf


@pytest.fixture
def in_memory_db():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_zero_distance_analytics_protection(in_memory_db):
    """Verifies that a session with 0 distance does not cause ZeroDivisionError and sets efficiency to None."""
    session = SimulationSession(
        session_uuid="test-zero-dist",
        start_time=datetime.now(timezone.utc),
        status="COMPLETED",
        driving_profile="CITY",
        driver_style="NORMAL",
        starting_soc=90.0,
        ending_soc=90.0,
        total_distance_km=0.0,
        total_energy_consumed_kwh=0.0
    )
    in_memory_db.add(session)
    in_memory_db.commit()

    analytics = compute_session_analytics(in_memory_db, session.id)
    assert analytics is not None
    assert analytics["session_id"] == session.id
    assert analytics["distance_km"] == 0.0
    assert analytics["energy_efficiency_kwh_per_100km"] is None
    assert analytics["efficiency_status"] in ["NO_DISTANCE_RECORDED", "ZERO_DISTANCE"]


def test_session_energy_and_regeneration_calculation(in_memory_db):
    """Verifies that cumulative telemetry meters are subtracted rather than summed."""
    t0 = datetime.now(timezone.utc)
    session = SimulationSession(
        session_uuid="test-session-energy",
        start_time=t0,
        status="COMPLETED",
        driving_profile="CITY",
        driver_style="NORMAL",
        starting_soc=90.0,
        ending_soc=87.0
    )
    in_memory_db.add(session)
    in_memory_db.commit()

    # Add 3 telemetry records representing cumulative meters
    r1 = TelemetryRecord(
        session_id=session.id,
        timestamp=t0,
        speed=30.0,
        distance_km=0.1,
        energy_consumed_kwh=0.05,
        regenerative_energy_kwh=0.01,
        battery_soc=90.0,
        battery_temperature=25.0,
        motor_temperature=30.0
    )
    r2 = TelemetryRecord(
        session_id=session.id,
        timestamp=t0 + timedelta(seconds=10),
        speed=60.0,
        distance_km=0.3,
        energy_consumed_kwh=0.12,
        regenerative_energy_kwh=0.02,
        battery_soc=88.5,
        battery_temperature=26.0,
        motor_temperature=35.0
    )
    r3 = TelemetryRecord(
        session_id=session.id,
        timestamp=t0 + timedelta(seconds=20),
        speed=45.0,
        distance_km=0.5,
        energy_consumed_kwh=0.20,
        regenerative_energy_kwh=0.05,
        battery_soc=87.0,
        battery_temperature=27.0,
        motor_temperature=38.0
    )
    in_memory_db.add_all([r1, r2, r3])
    in_memory_db.commit()

    analytics = compute_session_analytics(in_memory_db, session.id)
    assert analytics is not None
    # Distance = 0.5 - 0.1 = 0.4 km
    assert abs(analytics["distance_km"] - 0.4) < 1e-3
    # Total consumed = 0.20 - 0.05 = 0.15 kWh
    assert abs(analytics["total_energy_consumed_kwh"] - 0.15) < 1e-3
    # Regen = 0.05 - 0.01 = 0.04 kWh
    assert abs(analytics["total_regenerated_energy_kwh"] - 0.04) < 1e-3
    # Net energy = 0.15 - 0.04 = 0.11 kWh
    assert abs(analytics["net_energy_kwh"] - 0.11) < 1e-3
    # Efficiency = (0.11 / 0.4) * 100 = 27.5 kWh / 100km
    assert analytics["energy_efficiency_kwh_per_100km"] == 27.5
    # Max temperatures
    assert analytics["battery"]["max_temperature_c"] == 27.0
    assert analytics["motor"]["max_temperature_c"] == 38.0


def test_session_comparability_warnings(in_memory_db):
    """Verifies that comparability warnings flag mismatched profiles, driver styles, and starting SOC."""
    s1 = SimulationSession(
        session_uuid="s1",
        start_time=datetime.now(timezone.utc),
        status="COMPLETED",
        driving_profile="CITY",
        driver_style="NORMAL",
        starting_soc=90.0,
        total_duration_seconds=120.0,
        total_distance_km=2.0,
        total_energy_consumed_kwh=0.4
    )
    s2 = SimulationSession(
        session_uuid="s2",
        start_time=datetime.now(timezone.utc),
        status="COMPLETED",
        driving_profile="HIGHWAY",
        driver_style="AGGRESSIVE",
        starting_soc=65.0,  # > 10% delta
        total_duration_seconds=15.0,  # < 30s warning
        total_distance_km=0.5,
        total_energy_consumed_kwh=0.2
    )
    in_memory_db.add_all([s1, s2])
    in_memory_db.commit()

    comparison = compare_sessions(in_memory_db, [s1.id, s2.id])
    assert "comparability_warnings" in comparison
    warnings_text = " ".join(comparison["comparability_warnings"])
    assert "Mixed driving profiles detected" in warnings_text
    assert "Different driver styles" in warnings_text
    assert "Starting State of Charge varies significantly" in warnings_text
    assert "short duration" in warnings_text


def test_ai_prediction_evaluation_guards(in_memory_db):
    """Verifies that short distance sessions return INSUFFICIENT_COMPARABLE_DATA instead of fake accuracy."""
    session = SimulationSession(
        session_uuid="s-short",
        start_time=datetime.now(timezone.utc),
        status="COMPLETED",
        driving_profile="CITY",
        driver_style="NORMAL",
        starting_soc=90.0,
        total_distance_km=0.05  # < 0.2 km
    )
    in_memory_db.add(session)
    in_memory_db.commit()

    pred = AIPredictionRecord(
        session_id=session.id,
        timestamp=datetime.now(timezone.utc),
        driving_profile="CITY",
        driver_style="NORMAL",
        predicted_energy_consumption=14.5,
        estimated_range=320.0
    )
    in_memory_db.add(pred)
    in_memory_db.commit()

    res = evaluate_ai_predictions(in_memory_db, session.id)
    assert res["status"] == "INSUFFICIENT_COMPARABLE_DATA"
    assert "statistically valid ground-truth" in res["reason"]


def test_pdf_generation_validity(in_memory_db):
    """Verifies that generate_session_pdf returns valid non-empty PDF bytes beginning with %PDF."""
    session_data = {
        "session_id": 99,
        "session_uuid": "test-uuid-pdf",
        "status": "COMPLETED",
        "start_time": "2026-11-07T12:00:00Z",
        "end_time": "2026-11-07T12:15:00Z",
        "driving_profile": "CITY",
        "driver_style": "NORMAL",
        "record_count": 10,
        "duration_seconds": 900.0,
        "distance_km": 8.5,
        "starting_soc": 90.0,
        "ending_soc": 85.0,
        "soc_consumed": 5.0,
        "starting_soh": 100.0,
        "ending_soh": 99.9,
        "average_speed_kmh": 34.0,
        "maximum_speed_kmh": 58.0,
        "total_energy_consumed_kwh": 1.45,
        "total_regenerated_energy_kwh": 0.25,
        "net_energy_kwh": 1.20,
        "regeneration_ratio_pct": 17.24,
        "energy_efficiency_kwh_per_100km": 14.12,
        "battery": {
            "avg_voltage_v": 395.0,
            "avg_current_a": 12.0,
            "peak_power_kw": 45.0,
            "avg_temperature_c": 28.5,
            "max_temperature_c": 31.0,
            "temperature_rise_c": 3.0
        },
        "motor": {
            "avg_rpm": 2500,
            "max_rpm": 4200,
            "avg_power_kw": 11.5,
            "peak_power_kw": 43.0,
            "avg_temperature_c": 38.0,
            "max_temperature_c": 46.0,
            "temperature_rise_c": 9.0
        },
        "counts": {
            "diagnostic_events": 0,
            "ai_predictions": 1,
            "optimizer_records": 1
        }
    }

    samples = [
        {"relative_time_sec": 0, "speed_kmh": 0, "battery_soc": 90.0, "battery_power_kw": 0.0},
        {"relative_time_sec": 10, "speed_kmh": 30, "battery_soc": 89.8, "battery_power_kw": 12.0},
        {"relative_time_sec": 20, "speed_kmh": 50, "battery_soc": 89.5, "battery_power_kw": 25.0},
    ]

    pdf_bytes = generate_session_pdf(session_data, samples, [])
    assert isinstance(pdf_bytes, bytes)
    assert len(pdf_bytes) > 1000
    # PDF specification magic header
    assert pdf_bytes.startswith(b"%PDF-")
