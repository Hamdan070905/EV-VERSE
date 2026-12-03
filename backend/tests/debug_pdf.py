from database.connection import SessionLocal
from analytics.services import compute_session_analytics
from database.models import TelemetryRecord, DiagnosticEvent
from analytics.report_generator import generate_session_pdf

db = SessionLocal()
ana = compute_session_analytics(db, 1)
print("Analytics computed successfully:", ana is not None)

records = db.query(TelemetryRecord).filter(TelemetryRecord.session_id == 1).order_by(TelemetryRecord.timestamp.asc()).limit(500).all()
t0 = records[0].timestamp if records else None
samples = [
    {
        "relative_time_sec": (r.timestamp - t0).total_seconds() if (r.timestamp and t0) else 0.0,
        "speed_kmh": r.speed or 0.0,
        "battery_soc": r.battery_soc or 90.0,
        "battery_power_kw": r.battery_power_kw or 0.0,
        "battery_temperature": r.battery_temperature or 25.0,
        "motor_temperature": r.motor_temperature or 25.0
    }
    for r in records
]
print("Telemetry samples count:", len(samples))

try:
    pdf = generate_session_pdf(ana, samples, [])
    print("PDF bytes generated:", len(pdf))
except Exception as e:
    import traceback
    traceback.print_exc()
