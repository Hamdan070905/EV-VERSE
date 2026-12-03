
class ThermalManager:

    def __init__(self, config, battery, motor_thermal):

        self.config = config
        self.battery = battery
        self.motor_thermal = motor_thermal

    def calculate_cooling_level(self, temperature, warning, cutoff):

        if temperature <= warning:
            return 0.0

        if temperature >= cutoff:
            return 1.0

        return (
            (temperature - warning) /
            (cutoff - warning)
        )

    def update(self, motor_power, dt):

        c = self.config

        battery_temperature = self.battery.temperature

        battery_cooling = self.calculate_cooling_level(
            battery_temperature,
            c.battery_derating_temperature,
            c.battery_cutoff_temperature
        )

        motor_cooling = self.calculate_cooling_level(
            self.motor_thermal.temperature,
            c.motor_derating_temperature,
            c.motor_cutoff_temperature
        )

        motor_state = self.motor_thermal.update(
            motor_power=motor_power,
            dt=dt,
            cooling_level=motor_cooling
        )

        if battery_temperature >= c.battery_cutoff_temperature:
            battery_status = "CRITICAL"
        elif battery_temperature >= c.battery_derating_temperature:
            battery_status = "WARNING"
        else:
            battery_status = "NORMAL"

        if (
            battery_status == "CRITICAL"
            or motor_state["motor_thermal_status"] == "CRITICAL"
        ):
            overall_status = "CRITICAL"

        elif (
            battery_status == "WARNING"
            or motor_state["motor_thermal_status"] == "WARNING"
        ):
            overall_status = "WARNING"

        else:
            overall_status = "NORMAL"

        return {
            "battery_temperature": round(
                battery_temperature, 2
            ),
            "motor_temperature": round(
                motor_state["motor_temperature"], 2
            ),
            "battery_cooling_level": round(
                battery_cooling, 3
            ),
            "motor_cooling_level": round(
                motor_cooling, 3
            ),
            "motor_power_factor": round(
                motor_state["motor_power_factor"], 3
            ),
            "battery_thermal_status": battery_status,
            "motor_thermal_status": motor_state["motor_thermal_status"],
            "thermal_status": overall_status
        }
