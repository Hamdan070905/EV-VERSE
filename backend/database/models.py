from datetime import datetime, timezone
import uuid

from sqlalchemy import (
    Column, Integer, Float, String, DateTime, ForeignKey, Index, Boolean
)
from sqlalchemy.orm import relationship

from database.connection import Base


def utcnow():
    return datetime.now(timezone.utc)


class SimulationSession(Base):
    __tablename__ = "simulation_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_uuid = Column(String(36), unique=True, nullable=False, default=lambda: str(uuid.uuid4()), index=True)
    start_time = Column(DateTime, default=utcnow, nullable=False, index=True)
    end_time = Column(DateTime, nullable=True)
    status = Column(String(20), default="RUNNING", nullable=False, index=True)  # RUNNING, COMPLETED, STOPPED

    driving_profile = Column(String(30), default="CITY", nullable=False)
    driver_style = Column(String(30), default="NORMAL", nullable=False)

    total_duration_seconds = Column(Float, default=0.0)
    total_distance_km = Column(Float, default=0.0)
    starting_soc = Column(Float, default=90.0)
    ending_soc = Column(Float, nullable=True)
    starting_soh = Column(Float, default=100.0)
    ending_soh = Column(Float, nullable=True)

    average_speed_kmh = Column(Float, default=0.0)
    maximum_speed_kmh = Column(Float, default=0.0)
    total_energy_consumed_kwh = Column(Float, default=0.0)
    total_regenerated_energy_kwh = Column(Float, default=0.0)

    # Relationships
    telemetry_records = relationship("TelemetryRecord", back_populates="session", cascade="all, delete-orphan")
    ai_predictions = relationship("AIPredictionRecord", back_populates="session")
    optimizer_records = relationship("OptimizerRecord", back_populates="session")
    diagnostic_events = relationship("DiagnosticEvent", back_populates="session")


class TelemetryRecord(Base):
    __tablename__ = "telemetry_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("simulation_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    timestamp = Column(DateTime, default=utcnow, nullable=False, index=True)

    speed = Column(Float, default=0.0)
    acceleration = Column(Float, default=0.0)
    battery_soc = Column(Float, default=90.0)
    battery_soh = Column(Float, default=100.0)
    battery_voltage = Column(Float, default=400.0)
    battery_current = Column(Float, default=0.0)
    battery_power_kw = Column(Float, default=0.0)
    battery_temperature = Column(Float, default=25.0)
    motor_temperature = Column(Float, default=25.0)
    motor_power_kw = Column(Float, default=0.0)
    motor_rpm = Column(Float, default=0.0)
    distance_km = Column(Float, default=0.0)
    energy_consumed_kwh = Column(Float, default=0.0)
    regenerative_energy_kwh = Column(Float, default=0.0)
    road_slope = Column(Float, default=0.0)
    driving_profile = Column(String(30), default="CITY")
    driver_style = Column(String(30), default="NORMAL")

    session = relationship("SimulationSession", back_populates="telemetry_records")

    __table_args__ = (
        Index("idx_telemetry_session_time", "session_id", "timestamp"),
    )


class AIPredictionRecord(Base):
    __tablename__ = "ai_prediction_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("simulation_sessions.id", ondelete="SET NULL"), nullable=True, index=True)
    timestamp = Column(DateTime, default=utcnow, nullable=False, index=True)

    driving_profile = Column(String(30), default="CITY")
    driver_style = Column(String(30), default="NORMAL")
    predicted_energy_consumption = Column(Float, nullable=True)
    estimated_range = Column(Float, nullable=True)
    prediction_source = Column(String(50), default="XGBoost Pipeline")

    session = relationship("SimulationSession", back_populates="ai_predictions")


class OptimizerRecord(Base):
    __tablename__ = "optimizer_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("simulation_sessions.id", ondelete="SET NULL"), nullable=True, index=True)
    timestamp = Column(DateTime, default=utcnow, nullable=False, index=True)

    driving_profile = Column(String(30), default="CITY")
    baseline_driver_style = Column(String(30), default="NORMAL")
    recommended_driver_style = Column(String(30), default="ECO")
    predicted_energy_consumption = Column(Float, nullable=True)
    estimated_range = Column(Float, nullable=True)
    energy_savings = Column(Float, default=0.0)
    improvement_percentage = Column(Float, default=0.0)
    safety_status = Column(String(20), default="NORMAL")
    recommendation_reason = Column(String(255), nullable=True)

    session = relationship("SimulationSession", back_populates="optimizer_records")


class DiagnosticEvent(Base):
    __tablename__ = "diagnostic_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("simulation_sessions.id", ondelete="SET NULL"), nullable=True, index=True)
    timestamp = Column(DateTime, default=utcnow, nullable=False, index=True)

    anomaly_detected = Column(Boolean, default=False, index=True)
    anomaly_type = Column(String(50), nullable=True)
    severity = Column(String(20), default="NORMAL", index=True)  # NORMAL, WARNING, CRITICAL
    probability = Column(Float, default=0.0)
    description = Column(String(255), nullable=True)

    session = relationship("SimulationSession", back_populates="diagnostic_events")

    __table_args__ = (
        Index("idx_diag_session_type", "session_id", "anomaly_type", "severity"),
    )
