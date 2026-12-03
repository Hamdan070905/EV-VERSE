import requests
import json

API_BASE = "http://127.0.0.1:8000"

def test_controlled_fault_injections():
    print("=== EXECUTING CONTROLLED FAULT INJECTIONS ===")

    # 1. Battery Overheating
    r1 = requests.post(f"{API_BASE}/api/diagnostics/inject", json={"battery_temperature": 65.0}).json()
    res1 = r1["analysis"]
    print(f"1. Overheating (65C): Status={res1.get('overall_status')} | Faults={[f['type'] for f in res1.get('faults', [])]}")
    assert res1.get("overall_status") == "CRITICAL"
    assert any(f["type"] == "BATTERY_OVERHEATING" for f in res1.get("faults", []))

    # 2. Low Battery Voltage (< 310V, e.g. 300V)
    r2 = requests.post(f"{API_BASE}/api/diagnostics/inject", json={"battery_voltage": 300.0}).json()
    res2 = r2["analysis"]
    print(f"2. Low Voltage (300V): Status={res2.get('overall_status')} | Faults={[f['type'] for f in res2.get('faults', [])]}")
    assert res2.get("overall_status") == "CRITICAL"
    assert any(f["type"] == "LOW_BATTERY_VOLTAGE" for f in res2.get("faults", []))

    # 3. Battery Overcurrent (> 500A, e.g. 520A)
    r3 = requests.post(f"{API_BASE}/api/diagnostics/inject", json={"battery_current": 520.0}).json()
    res3 = r3["analysis"]
    print(f"3. Overcurrent (520A): Status={res3.get('overall_status')} | Faults={[f['type'] for f in res3.get('faults', [])]}")
    assert res3.get("overall_status") == "CRITICAL"
    assert any(f["type"] == "BATTERY_OVERCURRENT" for f in res3.get("faults", []))

    # 4. Motor Overpower (> 160kW, e.g. 170kW)
    r4 = requests.post(f"{API_BASE}/api/diagnostics/inject", json={"motor_power_kw": 170.0}).json()
    res4 = r4["analysis"]
    print(f"4. Motor Overpower (170kW): Status={res4.get('overall_status')} | Faults={[f['type'] for f in res4.get('faults', [])]}")
    assert res4.get("overall_status") == "CRITICAL"
    assert any(f["type"] == "MOTOR_OVERPOWER" for f in res4.get("faults", []))

    # 5. Normal Recovery
    r5 = requests.post(f"{API_BASE}/api/diagnostics/inject", json={
        "battery_temperature": 25.0,
        "battery_voltage": 395.0,
        "battery_current": 20.0,
        "motor_power_kw": 15.0
    }).json()
    res5 = r5["analysis"]
    print(f"5. Normal Recovery: Status={res5.get('overall_status')} | Fault Count={res5.get('fault_count')}")
    assert res5.get("overall_status") == "NORMAL"
    assert res5.get("fault_count") == 0

    print("ALL 4 FAULT INJECTIONS AND NORMAL RECOVERY VERIFIED SUCCESSFULLY!")

if __name__ == "__main__":
    test_controlled_fault_injections()
