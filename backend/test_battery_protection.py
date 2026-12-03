
from config import EVConfig
from simulation.engine import EVSimulationEngine


print("\n===================================")
print("EVVERSE BATTERY SAFETY TESTS")
print("===================================")

# TEST 1: Nearly full battery
config = EVConfig(initial_soc=99.9)
ev = EVSimulationEngine(config)

# Build up vehicle speed.
for _ in range(200):
    result = ev.step(acceleration=0.7)

# Apply braking.
result = ev.step(acceleration=0.0, brake=0.7)

print("\nTEST 1: NEARLY FULL BATTERY")
print("SOC:", result["battery_soc"], "%")
print("Regenerative force:", result["regenerative_force"], "N")
print("Friction brake force:", result["friction_brake_force"], "N")
print("Battery current:", result["battery_current"], "A")

if (
    result["regenerative_force"] >= 0
    and result["friction_brake_force"] > 0
):
    print("PASS: Charging limit is respected; friction braking assists.")
else:
    print("CHECK: Review full-battery braking behaviour.")


# TEST 2: Overheated battery
config = EVConfig(initial_battery_temperature=60.0)
ev = EVSimulationEngine(config)

available_power = ev.battery.get_max_discharge_power()

print("\nTEST 2: OVERHEATED BATTERY")
print("Battery temperature:", ev.battery.temperature, "°C")
print("Available discharge power:", round(available_power, 2), "W")

if available_power == 0:
    print("PASS: Battery discharge is disabled at cutoff temperature.")
else:
    print("CHECK: Thermal power protection needs review.")


# TEST 3: Battery at minimum SOC
config = EVConfig(initial_soc=5.0)
ev = EVSimulationEngine(config)

available_power = ev.battery.get_max_discharge_power()

print("\nTEST 3: MINIMUM BATTERY SOC")
print("Battery SOC:", ev.battery.soc, "%")
print("Available discharge power:", round(available_power, 2), "W")

if available_power == 0:
    print("PASS: Battery discharge is disabled at minimum SOC.")
else:
    print("CHECK: Minimum SOC protection needs review.")
