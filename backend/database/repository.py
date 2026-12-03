import uuid
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from database.models import (
    SimulationSession,
    TelemetryRecord,
    AIPredictionRecord,
    OptimizerRecord,
    DiagnosticEvent
)


def utcnow():
    return datetime.now(timezone.utc)


class SimulationRepository:

    @staticmethod
    def create_session(
        db: Session,
        driving_profile: str = "CITY",
        driver_style: str = "NORMAL",
        starting_soc: float = 90.0,
        starting_soh: float = 100.0
    ) -> SimulationSession:
        # Finalize any previously lingering RUNNING sessions as INTERRUPTED
        lingering = db.query(SimulationSession).filter(SimulationSession.status == "RUNNING").all()
        for s in lingering:
            s.status = "INTERRUPTED"
            s.end_time = utcnow()
        if lingering:
            db.commit()

        session = SimulationSession(
            session_uuid=str(uuid.uuid4()),
            start_time=utcnow(),
            status="RUNNING",
            driving_profile=driving_profile,
            driver_style=driver_style,
            starting_soc=starting_soc,
            ending_soc=starting_soc,
            starting_soh=starting_soh,
            ending_soh=starting_soh
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        return session

    @staticmethod
    def get_session_by_id(db: Session, session_id: int) -> SimulationSession | None:
        return db.query(SimulationSession).filter(SimulationSession.id == session_id).first()

    @staticmethod
    def get_session_by_uuid(db: Session, session_uuid: str) -> SimulationSession | None:
        return db.query(SimulationSession).filter(SimulationSession.session_uuid == session_uuid).first()

    @staticmethod
    def get_active_session(db: Session) -> SimulationSession | None:
        return db.query(SimulationSession).filter(SimulationSession.status == "RUNNING").order_by(desc(SimulationSession.id)).first()

    @staticmethod
    def finalize_session(
        db: Session,
        session_id: int,
        status: str = "COMPLETED",
        final_telemetry: dict | None = None
    ) -> SimulationSession | None:
        session = db.query(SimulationSession).filter(SimulationSession.id == session_id).first()
        if not session:
            return None

        session.status = status
        session.end_time = utcnow()

        # Aggregate stats from TelemetryRecord if available
        stats = db.query(
            func.avg(TelemetryRecord.speed),
            func.max(TelemetryRecord.speed),
            func.max(TelemetryRecord.distance_km),
            func.max(TelemetryRecord.energy_consumed_kwh),
            func.max(TelemetryRecord.regenerative_energy_kwh)
        ).filter(TelemetryRecord.session_id == session_id).first()

        avg_speed, max_speed, max_dist, total_energy, total_regen = stats

        if final_telemetry:
            session.ending_soc = final_telemetry.get("battery_soc", session.ending_soc)
            session.ending_soh = final_telemetry.get("battery_soh", session.ending_soh)
            session.total_distance_km = final_telemetry.get("distance_km", session.total_distance_km)
            session.total_duration_seconds = final_telemetry.get("time", session.total_duration_seconds)
            session.total_energy_consumed_kwh = final_telemetry.get("energy_consumed_kwh", session.total_energy_consumed_kwh)
            session.total_regenerated_energy_kwh = final_telemetry.get("regenerative_energy_kwh", session.total_regenerated_energy_kwh)
        else:
            if max_dist is not None:
                session.total_distance_km = float(max_dist)
            if total_energy is not None:
                session.total_energy_consumed_kwh = float(total_energy)

        if avg_speed is not None:
            session.average_speed_kmh = round(float(avg_speed), 2)
        if max_speed is not None:
            session.maximum_speed_kmh = round(float(max_speed), 2)
        if total_regen is not None:
            session.total_regenerated_energy_kwh = round(float(total_regen), 4)

        if session.start_time and session.end_time and session.total_duration_seconds == 0:
            duration = (session.end_time - session.start_time).total_seconds()
            session.total_duration_seconds = round(max(0.0, duration), 2)

        db.commit()
        db.refresh(session)
        return session

    @staticmethod
    def save_telemetry_batch(db: Session, session_id: int, telemetry_data: dict, driving_profile: str, driver_style: str):
        record = TelemetryRecord(
            session_id=session_id,
            timestamp=utcnow(),
            speed=float(telemetry_data.get("speed_kmh", 0.0)),
            acceleration=float(telemetry_data.get("acceleration", 0.0)),
            battery_soc=float(telemetry_data.get("battery_soc", 90.0)),
            battery_soh=float(telemetry_data.get("battery_soh", 100.0)),
            battery_voltage=float(telemetry_data.get("battery_voltage", 400.0)),
            battery_current=float(telemetry_data.get("battery_current", 0.0)),
            battery_power_kw=float(telemetry_data.get("battery_power_kw", 0.0)),
            battery_temperature=float(telemetry_data.get("battery_temperature", 25.0)),
            motor_temperature=float(telemetry_data.get("motor_temperature", 25.0)),
            motor_power_kw=float(telemetry_data.get("motor_power_kw", 0.0)),
            motor_rpm=float(telemetry_data.get("motor_rpm", 0.0)),
            distance_km=float(telemetry_data.get("distance_km", 0.0)),
            energy_consumed_kwh=float(telemetry_data.get("energy_consumed_kwh", 0.0)),
            regenerative_energy_kwh=float(telemetry_data.get("regenerative_energy_kwh", 0.0)),
            road_slope=float(telemetry_data.get("road_slope", 0.0)),
            driving_profile=driving_profile,
            driver_style=driver_style
        )
        db.add(record)
        db.commit()
        return record

    @staticmethod
    def save_prediction(
        db: Session,
        session_id: int | None,
        driving_profile: str,
        driver_style: str,
        predicted_energy: float | None,
        estimated_range: float | None,
        source: str = "XGBoost Pipeline"
    ):
        record = AIPredictionRecord(
            session_id=session_id,
            timestamp=utcnow(),
            driving_profile=driving_profile,
            driver_style=driver_style,
            predicted_energy_consumption=predicted_energy,
            estimated_range=estimated_range,
            prediction_source=source
        )
        db.add(record)
        db.commit()
        return record

    @staticmethod
    def save_optimizer_result(
        db: Session,
        session_id: int | None,
        driving_profile: str,
        baseline_style: str,
        recommended_style: str,
        energy_consumption: float | None,
        estimated_range: float | None,
        energy_savings: float,
        improvement_pct: float,
        safety_status: str,
        reason: str | None
    ):
        record = OptimizerRecord(
            session_id=session_id,
            timestamp=utcnow(),
            driving_profile=driving_profile,
            baseline_driver_style=baseline_style,
            recommended_driver_style=recommended_style,
            predicted_energy_consumption=energy_consumption,
            estimated_range=estimated_range,
            energy_savings=energy_savings,
            improvement_percentage=improvement_pct,
            safety_status=safety_status,
            recommendation_reason=reason
        )
        db.add(record)
        db.commit()
        return record

    @staticmethod
    def save_diagnostic_event(
        db: Session,
        session_id: int | None,
        anomaly_detected: bool,
        anomaly_type: str | None,
        severity: str,
        probability: float,
        description: str | None
    ):
        # Deduplication: Check if an identical event occurred within the last 5 seconds for this session
        recent = db.query(DiagnosticEvent).filter(
            DiagnosticEvent.session_id == session_id,
            DiagnosticEvent.anomaly_type == anomaly_type,
            DiagnosticEvent.severity == severity
        ).order_by(desc(DiagnosticEvent.id)).first()

        if recent:
            # If same event exists and is recent (e.g. within 5 seconds), avoid redundant spam
            now = utcnow()
            # If naive/aware mismatch
            delta_sec = (now - recent.timestamp.replace(tzinfo=timezone.utc) if recent.timestamp.tzinfo is None else now - recent.timestamp).total_seconds()
            if delta_sec < 5.0:
                return recent

        event = DiagnosticEvent(
            session_id=session_id,
            timestamp=utcnow(),
            anomaly_detected=anomaly_detected,
            anomaly_type=anomaly_type,
            severity=severity,
            probability=probability,
            description=description
        )
        db.add(event)
        db.commit()
        return event

    @staticmethod
    def list_sessions(db: Session, limit: int = 50, offset: int = 0):
        total = db.query(func.count(SimulationSession.id)).scalar()
        items = db.query(SimulationSession).order_by(desc(SimulationSession.id)).offset(offset).limit(limit).all()
        return total, items
