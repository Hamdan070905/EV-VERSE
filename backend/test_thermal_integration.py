
from config import EVConfig
from simulation.engine import EVSimulationEngine


def main():

    config = EVConfig()
    engine = EVSimulationEngine(config)

    print("\n====================================")
    print("EVVERSE THERMAL ENGINE INTEGRATION")
    print("====================================")

    # TEST 1: Normal operation
    normal = engine.step(acceleration=0.5)

    print("\nTEST 1: NORMAL EV OPERATION")
    print("Speed:", normal["speed_kmh"], "km/h")
    print("Motor temperature:", normal["motor_temperature"], "C")
    print("Motor power factor:", normal["motor_power_factor"])
    print("Thermal status:", normal["thermal_status"])

    # TEST 2: Motor temperature derating
    engine.motor_thermal.temperature = 120

    hot = engine.step(acceleration=0.5)

    print("\nTEST 2: MOTOR THERMAL DERATING")
    print("Motor temperature:", hot["motor_temperature"], "C")
    print("Motor power factor:", hot["motor_power_factor"])
    print("Motor power:", hot["motor_power_kw"], "kW")

    # TEST 3: Critical motor protection
    engine.motor_thermal.temperature = 145

    critical = engine.step(acceleration=0.5)

    print("\nTEST 3: MOTOR CRITICAL PROTECTION")
    print("Motor temperature:", critical["motor_temperature"], "C")
    print("Motor power factor:", critical["motor_power_factor"])
    print("Motor power:", critical["motor_power_kw"], "kW")
    print("Thermal status:", critical["thermal_status"])

    # TEST 4: Battery active cooling
    engine.battery.temperature = 50

    before = engine.battery.temperature

    battery_result = engine.step(acceleration=0.2)

    after = battery_result["battery_temperature"]

    print("\nTEST 4: BATTERY ACTIVE COOLING")
    print("Temperature before:", before, "C")
    print("Temperature after:", after, "C")
    print(
        "Cooling level:",
        battery_result["battery_cooling_level"]
    )
    print("Thermal status:", battery_result["thermal_status"])


if __name__ == "__main__":
    main()
