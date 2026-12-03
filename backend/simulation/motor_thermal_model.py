
class MotorThermalModel:

    def __init__(self, config):
        self.config = config
        self.temperature = config.initial_motor_temperature

    def get_power_factor(self):
        c = self.config

        if self.temperature >= c.motor_cutoff_temperature:
            return 0.0

        if self.temperature <= c.motor_derating_temperature:
            return 1.0

        return (
            (c.motor_cutoff_temperature - self.temperature) /
            (c.motor_cutoff_temperature - c.motor_derating_temperature)
        )

    def get_status(self):
        c = self.config

        if self.temperature >= c.motor_cutoff_temperature:
            return "CRITICAL"

        if self.temperature >= c.motor_derating_temperature:
            return "WARNING"

        return "NORMAL"

    def update(self, motor_power, dt, cooling_level=0.0):

        if dt <= 0:
            raise ValueError("Time step must be positive")

        if not 0 <= cooling_level <= 1:
            raise ValueError("Cooling level must be between 0 and 1")

        c = self.config

        # Motor heat generated from inefficiency
        motor_losses = abs(motor_power) * (1 - c.motor_efficiency)

        # Natural cooling
        natural_cooling = max(
            0.0,
            c.motor_cooling_coefficient *
            (self.temperature - c.ambient_temperature)
        )

        # Active cooling
        active_cooling = cooling_level * c.motor_cooling_max_power

        total_cooling = natural_cooling + active_cooling

        # Temperature change
        net_heat = motor_losses - total_cooling

        self.temperature += (
            net_heat * dt / c.motor_thermal_capacity
        )

        self.temperature = max(
            c.ambient_temperature,
            self.temperature
        )

        return {
            "motor_temperature": self.temperature,
            "motor_heat_loss": motor_losses,
            "motor_cooling": total_cooling,
            "motor_power_factor": self.get_power_factor(),
            "motor_status": self.get_status(),
            "motor_thermal_status": self.get_status()
        }
