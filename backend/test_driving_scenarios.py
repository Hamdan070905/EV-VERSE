
from simulation.engine import EVSimulationEngine
from simulation.drive_cycle import DriveCycleSimulator


scenarios = [
    ("CITY", "NORMAL"),
    ("HIGHWAY", "NORMAL"),
    ("UPHILL", "NORMAL"),
    ("DOWNHILL", "NORMAL"),
    ("CITY", "ECO"),
    ("CITY", "SPORT")
]

print("\n========================================")
print("EVVERSE INTELLIGENT DRIVING SIMULATOR")
print("========================================")

for profile, driver_style in scenarios:

    ev = EVSimulationEngine()

    simulator = DriveCycleSimulator(ev)

    results = simulator.run(
        profile=profile,
        driver_style=driver_style
    )

    final = results[-1]

    peak_speed = max(
        item["speed_kmh"] for item in results
    )

    total_regeneration = sum(
        max(0, -item["battery_power_kw"])
        * ev.config.time_step / 3600
        for item in results
    )

    total_consumption = (
        ev.config.battery_capacity *
        ev.config.initial_soc / 100
        - ev.battery.energy_remaining
    )

    print("\n----------------------------------------")
    print("PROFILE:", profile)
    print("DRIVER:", driver_style)
    print("----------------------------------------")

    print("Simulation time:", final["time"], "seconds")
    print("Final speed:", final["speed_kmh"], "km/h")
    print("Peak speed:", round(peak_speed, 2), "km/h")
    print("Distance:", final["distance_km"], "km")
    print("Final SOC:", final["battery_soc"], "%")
    print("Net energy consumed:", round(total_consumption, 4), "kWh")
    print("Regenerated energy:", round(total_regeneration, 5), "kWh")
    print("Battery temperature:", final["battery_temperature"], "°C")
    print("Battery SOH:", final["battery_soh"], "%")
