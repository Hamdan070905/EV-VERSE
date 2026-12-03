from simulation.engine import EVSimulationEngine

eng = EVSimulationEngine()

# Step at max speed and throttle
for _ in range(600):
    t = eng.step(acceleration=1.0, road_slope=0.0, brake=0.0)

print(f"Vehicle Speed: {t['speed_kmh']} km/h")
print(f"Motor Torque: {t['motor_torque']} Nm (Config max: {eng.config.max_motor_torque})")
print(f"Motor RPM: {t['motor_rpm']}")
print(f"Motor Mechanical Power: {t['motor_power_kw']} kW (Config max: {eng.config.max_motor_power / 1000.0} kW)")
print(f"Battery Electrical Power: {t['battery_power_kw']} kW")
print(f"Calculated Battery Power from Motor Power / Efficiency: {t['motor_power_kw'] / eng.config.motor_efficiency:.2f} kW")
