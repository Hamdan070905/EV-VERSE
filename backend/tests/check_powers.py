from simulation.engine import EVSimulationEngine
eng = EVSimulationEngine()

# Accelerate to 180 km/h
for _ in range(500):
    eng.step(acceleration=0.85, road_slope=0.0, brake=0.0)

t = eng.step(acceleration=0.85, road_slope=0.0, brake=0.0)
print(f"Speed: {t['speed_kmh']} km/h")
print(f"Motor Power (kW): {t['motor_power_kw']}")
print(f"Battery Power (kW): {t['battery_power_kw']}")
print(f"Motor Torque: {t['motor_torque']}")
print(f"Motor RPM: {t['motor_rpm']}")
