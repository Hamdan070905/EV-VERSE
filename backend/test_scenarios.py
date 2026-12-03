
from simulation.engine import EVSimulationEngine


scenarios = {
    "CITY ROAD": 0.0,
    "UPHILL ROAD": 0.12,
    "DOWNHILL ROAD": -0.12,
}


for name, slope in scenarios.items():

    ev = EVSimulationEngine()

    results = ev.run(
        duration=60,
        acceleration=1.0,
        road_slope=slope
    )

    final = results[-1]

    print("\n==============================")
    print(name)
    print("==============================")

    print("Speed:", final["speed_kmh"], "km/h")
    print("SOC:", final["battery_soc"], "%")
    print("Energy:", final["energy_consumed_kwh"], "kWh")
    print("Temperature:", final["battery_temperature"], "°C")
    print("Motor Power:", final["motor_power_kw"], "kW")
