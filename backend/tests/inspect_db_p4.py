from database.connection import SessionLocal
from database.models import TelemetryRecord

db = SessionLocal()
records = db.query(TelemetryRecord).filter(TelemetryRecord.session_id == 1).order_by(TelemetryRecord.timestamp.asc()).all()

# Downhill phase was around record 240 to 300
phase4_records = records[240:]
print(f"Phase 4 records count: {len(phase4_records)}")
sum_regen_phase4 = sum(r.regenerative_energy_kwh for r in phase4_records)
print(f"Sum of regenerative_energy_kwh in Phase 4: {sum_regen_phase4:.6f} kWh")

for i, r in enumerate(phase4_records[:15]):
    print(f"R{i}: speed={r.speed:.1f}, soc={r.battery_soc:.2f}, pwr={r.battery_power_kw:.1f}, regen_recorded={r.regenerative_energy_kwh:.6f}")
