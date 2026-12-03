from database.connection import SessionLocal
from database.models import TelemetryRecord

db = SessionLocal()
records = db.query(TelemetryRecord).filter(TelemetryRecord.session_id == 1).order_by(TelemetryRecord.timestamp.asc()).all()
print(f"Total telemetry records for Session 1: {len(records)}")

regens = [r.regenerative_energy_kwh for r in records]
print("First 10 regens:", regens[:10])
print("Last 10 regens:", regens[-10:])
print("Max regen:", max(regens) if regens else None)
print("Min regen:", min(regens) if regens else None)
print("Sum of positive regens:", sum(r for r in regens if r > 0))
