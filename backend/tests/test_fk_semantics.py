import pytest
from datetime import datetime, timezone
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.models import (
    Base,
    SimulationSession,
    TelemetryRecord,
    AIPredictionRecord,
    OptimizerRecord,
    DiagnosticEvent
)

def test_foreign_key_deletion_semantics():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    # Create session
    session = SimulationSession(
        session_uuid="fk-test-session",
        start_time=datetime.now(timezone.utc),
        status="COMPLETED"
    )
    db.add(session)
    db.commit()
    sid = session.id

    # Create children records
    tel = TelemetryRecord(session_id=sid, speed=50.0)
    pred = AIPredictionRecord(session_id=sid, predicted_energy_consumption=15.0)
    opt = OptimizerRecord(session_id=sid, baseline_driver_style="NORMAL")
    diag = DiagnosticEvent(session_id=sid, anomaly_type="NONE")

    db.add_all([tel, pred, opt, diag])
    db.commit()

    # Verify all were created with session_id = sid
    assert db.query(TelemetryRecord).filter(TelemetryRecord.session_id == sid).count() == 1
    assert db.query(AIPredictionRecord).filter(AIPredictionRecord.session_id == sid).count() == 1
    assert db.query(OptimizerRecord).filter(OptimizerRecord.session_id == sid).count() == 1
    assert db.query(DiagnosticEvent).filter(DiagnosticEvent.session_id == sid).count() == 1

    # Check relationships
    s_obj = db.query(SimulationSession).filter(SimulationSession.id == sid).first()
    assert len(s_obj.telemetry_records) == 1
    assert len(s_obj.ai_predictions) == 1
    assert len(s_obj.optimizer_records) == 1
    assert len(s_obj.diagnostic_events) == 1

    # Delete session through ORM
    db.delete(s_obj)
    db.commit()

    # Telemetry should be deleted (CASCADE)
    assert db.query(TelemetryRecord).filter(TelemetryRecord.id == tel.id).first() is None
    print("TelemetryRecord CASCADE: OK")

if __name__ == "__main__":
    test_foreign_key_deletion_semantics()
    print("FK test completed successfully!")
