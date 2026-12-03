
from config import EVConfig
from simulation.battery_model import BatteryModel


def run_test(name, power, duration=60):
    config = EVConfig()
    battery = BatteryModel(config)

    initial_soc = battery.soc
    initial_temperature = battery.temperature

    steps = int(duration / config.time_step)

    for _ in range(steps):
        result = battery.update_battery(
            electrical_power=power,
            dt=config.time_step
        )

    print("\n================================")
    print(name)
    print("================================")
    print("Requested Power:", power / 1000, "kW")
    print("Initial SOC:", round(initial_soc, 3), "%")
    print("Final SOC:", round(result["battery_soc"], 3), "%")
    print("Current:", round(result["battery_current"], 2), "A")
    print("Terminal Voltage:", round(result["battery_voltage"], 2), "V")
    print("Temperature:", round(result["battery_temperature"], 2), "°C")
    print("SOH:", round(result["battery_soh"], 5), "%")
    print("Remaining Energy:", round(result["battery_energy"], 4), "kWh")
    print("Power Limited:", result["power_limited"])


# Test 1: Normal battery discharge
run_test("NORMAL DISCHARGING", 30000)

# Test 2: Regenerative charging input
run_test("REGENERATIVE CHARGING", -20000)

# Test 3: Excessive power request
run_test("HIGH POWER SAFETY LIMIT", 500000)
