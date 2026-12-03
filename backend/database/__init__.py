from database.connection import engine, Base, SessionLocal
from database.models import (
    SimulationSession,
    TelemetryRecord,
    AIPredictionRecord,
    OptimizerRecord,
    DiagnosticEvent
)
from database.repository import SimulationRepository


def init_db():
    """Initializes all database tables and verifies connection."""
    Base.metadata.create_all(bind=engine)
    print("[EVVERSE DB] Database schema initialized at", engine.url)


__all__ = [
    "engine",
    "Base",
    "SessionLocal",
    "init_db",
    "SimulationSession",
    "TelemetryRecord",
    "AIPredictionRecord",
    "OptimizerRecord",
    "DiagnosticEvent",
    "SimulationRepository"
]
