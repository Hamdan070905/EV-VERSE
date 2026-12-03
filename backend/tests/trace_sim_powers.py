from simulation.engine import EVSimulationEngine
eng = EVSimulationEngine()

max_m_pwr = 0
max_b_pwr = 0

for step in range(1500):
    if step < 500:
        t = eng.step(acceleration=0.5, road_slope=0.0, brake=0.0)
    elif step < 1000:
        t = eng.step(acceleration=0.85, road_slope=0.0, brake=0.0)
    else:
        t = eng.step(acceleration=0.7, road_slope=0.12, brake=0.0)
    if t["motor_power_kw"] > max_m_pwr: max_m_pwr = t["motor_power_kw"]
    if t["battery_power_kw"] > max_b_pwr: max_b_pwr = t["battery_power_kw"]

print(f"Max Motor Power: {max_m_pwr} kW")
print(f"Max Battery Power: {max_b_pwr} kW")
