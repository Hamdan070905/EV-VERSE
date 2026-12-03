
from dataclasses import dataclass


@dataclass
class EVConfig:
    # Vehicle specifications
    vehicle_mass: float = 1800.0
    drag_coefficient: float = 0.28
    frontal_area: float = 2.3
    rolling_resistance: float = 0.012
    wheel_radius: float = 0.32

    # Battery specifications
    battery_capacity: float = 75.0
    initial_soc: float = 90.0
    min_soc: float = 5.0
    max_soc: float = 100.0
    battery_voltage: float = 400.0
    battery_internal_resistance: float = 0.08

    # Battery electrical safety limits
    max_discharge_current: float = 500.0
    max_charge_current: float = 200.0
    min_battery_voltage: float = 300.0
    max_battery_voltage: float = 450.0

    # Simplified battery degradation parameter
    soh_loss_per_kwh: float = 0.00002

    # Battery thermal specifications
    ambient_temperature: float = 25.0
    initial_battery_temperature: float = 25.0
    battery_thermal_capacity: float = 120000.0
    cooling_coefficient: float = 35.0
    battery_derating_temperature: float = 45.0
    battery_cutoff_temperature: float = 60.0

    # Motor specifications
    max_motor_power: float = 150000.0
    max_motor_torque: float = 310.0
    gear_ratio: float = 9.0
    drivetrain_efficiency: float = 0.92
    motor_efficiency: float = 0.93
    max_braking_deceleration: float = 6.0  # m/s²

    # Simulation settings
    time_step: float = 0.1
    air_density: float = 1.225
    gravity: float = 9.81

        # Motor thermal specifications
    initial_motor_temperature: float = 25.0
    motor_thermal_capacity: float = 18000.0
    motor_cooling_coefficient: float = 45.0
    motor_derating_temperature: float = 100.0
    motor_cutoff_temperature: float = 140.0

    # Thermal cooling system
    battery_cooling_max_power: float = 120.0
    motor_cooling_max_power: float = 150.0

    def validate(self):

        if self.vehicle_mass <= 0:
            raise ValueError("Vehicle mass must be positive")

        if self.battery_capacity <= 0:
            raise ValueError("Battery capacity must be positive")

        if not self.min_soc <= self.initial_soc <= self.max_soc:
            raise ValueError("Initial SOC is outside allowed limits")

        if not 0 <= self.min_soc < self.max_soc <= 100:
            raise ValueError("Invalid SOC boundaries")

        if self.battery_voltage <= 0:
            raise ValueError("Battery voltage must be positive")

        if self.battery_internal_resistance < 0:
            raise ValueError("Battery resistance cannot be negative")

        if self.max_discharge_current <= 0:
            raise ValueError("Maximum discharge current must be positive")

        if self.max_charge_current <= 0:
            raise ValueError("Maximum charge current must be positive")

        if self.time_step <= 0:
            raise ValueError("Time step must be positive")

        if not 0 < self.drivetrain_efficiency <= 1:
            raise ValueError("Invalid drivetrain efficiency")

        if not 0 < self.motor_efficiency <= 1:
            raise ValueError("Invalid motor efficiency")

        if self.battery_cutoff_temperature <= self.battery_derating_temperature:
            raise ValueError("Battery cutoff temperature must exceed derating temperature")

        if self.motor_cutoff_temperature <= self.motor_derating_temperature:
            raise ValueError("Motor cutoff temperature must exceed derating temperature")

        if self.motor_thermal_capacity <= 0:
            raise ValueError("Motor thermal capacity must be positive")

        if self.motor_cooling_coefficient < 0:
            raise ValueError("Motor cooling coefficient cannot be negative")
