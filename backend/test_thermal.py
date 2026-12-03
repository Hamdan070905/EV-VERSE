
from config import EVConfig
from simulation.battery_model import BatteryModel
from simulation.motor_thermal_model import MotorThermalModel
from simulation.thermal_manager import ThermalManager


def main():

    config = EVConfig()

    battery = BatteryModel(config)

    motor_thermal = MotorThermalModel(config)

    thermal = ThermalManager(
        config,
        battery,
        motor_thermal
    )

    print("\n================================")
    print("EVVERSE THERMAL MANAGEMENT TEST")
    print("================================")

    # Test 1: Normal operating temperature
    result = thermal.update(
        motor_power=50000,
        dt=1.0
    )

    print("\nTEST 1: NORMAL OPERATION")
    print(result)

    # Test 2: Battery temperature warning
    battery.temperature = 50

    result = thermal.update(
        motor_power=50000,
        dt=1.0
    )

    print("\nTEST 2: BATTERY HIGH TEMPERATURE")
    print(result)

    # Test 3: Motor temperature warning
    battery.temperature = 25
    motor_thermal.temperature = 110

    result = thermal.update(
        motor_power=50000,
        dt=1.0
    )

    print("\nTEST 3: MOTOR HIGH TEMPERATURE")
    print(result)

    # Test 4: Motor cutoff
    motor_thermal.temperature = 145

    result = thermal.update(
        motor_power=50000,
        dt=1.0
    )

    print("\nTEST 4: MOTOR CRITICAL TEMPERATURE")
    print(result)


if __name__ == "__main__":
    main()
