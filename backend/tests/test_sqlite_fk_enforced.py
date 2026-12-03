from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timezone

from database.models import (
    Base,
    SimulationSession,
    TelemetryRecord,
    AIPredictionRecord,
    OptimizerRecord,
    DiagnosticEvent
)

def test_fk_sqlite_preservation():
    engine = create_engine("sqlite:///:memory:")

    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    session = SimulationSession(
        session_uuid="fk-sqlite-test",
        start_time=datetime.now(timezone.utc),
        status="COMPLETED"
    )
    db.add(session)
    db.commit()
    sid = session.id

    tel = TelemetryRecord(session_id=sid, speed=60.0)
    pred = AIPredictionRecord(session_id=sid, predicted_energy_consumption=16.2)
    opt = OptimizerRecord(session_id=sid, baseline_driver_style="NORMAL")
    diag = DiagnosticEvent(session_id=sid, anomaly_type="NONE")

    db.add_all([tel, pred, opt, diag])
    db.commit()

    tel_id = tel.id
    pred_id = pred.id
    opt_id = opt.id
    diag_id = diag.id

    # Delete session
    s_obj = db.query(SimulationSession).filter(SimulationSession.id == sid).first()
    db.delete(s_obj)
    db.commit()

    # Telemetry should be deleted
    assert db.query(TelemetryRecord).filter(TelemetryRecord.id == tel_id).first() is None, "Telemetry should be CASCADE deleted"

    # AI Prediction, Optimizer, and Diagnostics should have session_id = NULL
    p_record = db.query(AIPredictionRecord).filter(AIPredictionRecord.id == pred_id).first()
    assert p_record is not None, "AI Prediction must survive session deletion"
    assert p_record.session_id is None, "AI Prediction session_id must be SET NULL"

    o_record = db.query(OptimizerRecord).filter(OptimizerRecord.id == opt_id).first()
    assert o_record is not None, "OptimizerRecord must survive session deletion"
    assert o_record.session_id is None, "OptimizerRecord session_id must be SET NULL"

    d_record = db.query(DiagnosticEvent).filter(DiagnosticEvent.id == diag_id).first()
    assert d_record is not None, "DiagnosticEvent must survive session deletion"
    assert d_record.session_id is None, "DiagnosticEvent session_id must be SET NULL"

    print("SUCCESS: SQLite foreign keys properly enforced with CASCADE on Telemetry and SET NULL on Standalone intelligence records!")

if __name__ == "__main__":
    test_fk_sqlite_preservation()
