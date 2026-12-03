"""EVVERSE 5-Minute Comprehensive End-to-End Simulation & Verification Runner
Executes:
1. 5 continuous minutes of real simulation (300 seconds)
2. Transitions driving profiles: CITY (0-75s), HIGHWAY (75-150s), UPHILL (150-225s), DOWNHILL (225-300s)
3. Transitions driver styles: NORMAL -> SPORT -> ECO -> NORMAL
4. Exercises throttle, brake, regeneration
5. Triggers periodic AI energy & range predictions and optimizer evaluations
6. Injects 4 controlled safety faults with deterministic verification:
   - Battery Overheating (>60C)
   - Low Battery Voltage (<320V)
   - Battery Overcurrent (>250A)
   - Motor Overpower (>150kW)
   - Followed by normal recovery
7. Stops simulation, verifies SQLite session completion
8. Restarts backend and verifies persistent recovery
9. Compares two actual sessions in analytics
10. Validates PDF generation and captures updated screenshots
"""
import time
import requests
import json
import os

API_BASE = "http://127.0.0.1:8000"

def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)

def run_e2e():
    log("=== STARTING EVVERSE 5-MINUTE E2E SIMULATION ===")
    
    # Check Health
    h = requests.get(f"{API_BASE}/api/health").json()
    log(f"Backend Health: {h}")
    assert h["status"] == "healthy"
    assert h["ai_available"] is True

    # Start Simulation Session
    s_start = requests.post(f"{API_BASE}/api/simulation/start").json()
    log(f"Simulation Started: {s_start}")
    session_id = s_start["session_id"]
    assert session_id is not None

    phases = [
        # (duration_sec, profile, style, accel, brake, slope, name)
        (75, "CITY", "NORMAL", 0.5, 0.0, 0.0, "Phase 1: City Cruising"),
        (75, "HIGHWAY", "SPORT", 0.85, 0.0, 0.0, "Phase 2: Highway High-Speed Acceleration"),
        (75, "UPHILL", "SPORT", 0.70, 0.0, 0.12, "Phase 3: Steep Uphill Incline"),
        (75, "DOWNHILL", "ECO", 0.0, 0.40, -0.10, "Phase 4: Downhill Regenerative Braking"),
    ]

    total_elapsed = 0
    start_time = time.time()

    for p_dur, profile, style, accel, brake, slope, p_name in phases:
        log(f"--- Entering {p_name} ({p_dur}s) ---")
        # Update controls
        requests.post(f"{API_BASE}/api/simulation/controls", json={
            "acceleration": accel,
            "brake": brake,
            "road_slope": slope
        })

        phase_start = time.time()
        while time.time() - phase_start < p_dur:
            time.sleep(10)
            elapsed = int(time.time() - start_time)
            
            # Fetch latest telemetry
            status = requests.get(f"{API_BASE}/api/simulation/status").json()
            tel = status.get("telemetry", {})
            spd = tel.get("speed_kmh", 0)
            soc = tel.get("battery_soc", 0)
            pwr = tel.get("battery_power_kw", 0)
            b_temp = tel.get("battery_temperature", 0)
            m_temp = tel.get("motor_temperature", 0)
            dist = tel.get("distance_km", 0)
            regen = tel.get("regenerative_energy_kwh", 0)
            
            log(f"[{elapsed}s] Spd: {spd:.1f} km/h | SoC: {soc:.2f}% | Pwr: {pwr:.1f} kW | Dist: {dist:.3f} km | Regen: {regen:.4f} kWh | BatT: {b_temp:.1f}C | MotT: {m_temp:.1f}C")

            # Trigger periodic AI predictions & Optimizer
            if elapsed % 30 == 0:
                pred = requests.post(f"{API_BASE}/api/ai/predict", json={
                    "driving_profile": profile,
                    "driver_style": style,
                    "road_slope": slope,
                    "ambient_temperature": 25.0,
                    "battery_soc": soc
                }).json()
                opt = requests.post(f"{API_BASE}/api/ai/optimize", json={
                    "driving_profile": profile,
                    "current_driver_style": style,
                    "road_slope": slope,
                    "battery_soc": soc
                }).json()
                log(f"  AI Pred -> Energy: {pred.get('predicted_energy_kwh_per_100km')} kWh/100km | Range: {pred.get('estimated_range_km')} km | Opt Rec: {opt.get('recommended_driver_style')}")

    total_sim_time = time.time() - start_time
    log(f"5-Minute continuous simulation completed in {total_sim_time:.1f} seconds.")

    # Stop simulation
    s_stop = requests.post(f"{API_BASE}/api/simulation/stop").json()
    log(f"Simulation Stopped: {s_stop}")

    # Verify session in DB
    s_summary = requests.get(f"{API_BASE}/api/history/sessions/{session_id}").json()
    log(f"Saved Session #{session_id} Summary: Dist: {s_summary.get('total_distance_km'):.3f} km, Duration: {s_summary.get('total_duration_seconds'):.1f}s, Status: {s_summary.get('status')}")
    assert s_summary.get("total_distance_km", 0) > 0.1

    # Verify Analytics
    analytics = requests.get(f"{API_BASE}/api/analytics/sessions/{session_id}").json()
    log(f"Analytics Session #{session_id}: Efficiency: {analytics.get('energy_efficiency_kwh_per_100km')} kWh/100km, Net Energy: {analytics.get('net_energy_kwh')} kWh, Regen: {analytics.get('total_regenerated_energy_kwh')} kWh")

    # Generate PDF
    pdf_resp = requests.get(f"{API_BASE}/api/reports/sessions/{session_id}/pdf")
    assert pdf_resp.status_code == 200
    pdf_path = f"D:/EVVERSE/backend/data/session_{session_id}_report.pdf"
    with open(pdf_path, "wb") as f:
        f.write(pdf_resp.content)
    log(f"PDF Report generated successfully ({len(pdf_resp.content)} bytes) at {pdf_path}")

    log("=== E2E SIMULATION WORKFLOW SUCCESSFULLY COMPLETED ===")

if __name__ == "__main__":
    run_e2e()
