
from simulation.engine import EVSimulationEngine


ev = EVSimulationEngine()

print("\n===================================")
print("EVVERSE REGENERATIVE BRAKING TEST")
print("===================================")

# Phase 1: Accelerate the vehicle.
for _ in range(200):
    result = ev.step(
        acceleration=0.7,
        road_slope=0.0
    )

print("\nAFTER ACCELERATION")
print("Speed:", result["speed_kmh"], "km/h")
print("SOC:", result["battery_soc"], "%")

soc_before_braking = result["battery_soc"]
speed_before_braking = result["speed_kmh"]

# Phase 2: Apply regenerative braking.
for _ in range(20):
    result = ev.step(
        acceleration=0.0,
        road_slope=0.0,
        brake=0.7
    )

print("\nAFTER REGENERATIVE BRAKING")
print("Speed:", result["speed_kmh"], "km/h")
print("SOC:", result["battery_soc"], "%")
print("Battery Current:", result["battery_current"], "A")
print("Battery Power:", result["battery_power_kw"], "kW")
print("Regenerative Force:", result["regenerative_force"], "N")
print("Friction Brake Force:", result["friction_brake_force"], "N")
print("Motor Power:", result["motor_power_kw"], "kW")

print("\nBATTERY RECOVERY")
print("SOC Before:", soc_before_braking, "%")
print("SOC After:", result["battery_soc"], "%")
print(
    "SOC Change:",
    round(result["battery_soc"] - soc_before_braking, 4),
    "%"
)

print("\nSPEED REDUCTION")
print(
    round(speed_before_braking - result["speed_kmh"], 2),
    "km/h"
)

if result["battery_current"] < 0:
    print("\nPASS: Battery is receiving regenerative energy.")
else:
    print("\nCHECK: No regenerative charging current detected.")
