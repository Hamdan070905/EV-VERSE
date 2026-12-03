
import math


class VehicleDynamics:

    def __init__(self, config):
        self.config = config

    def calculate_resistances(self, speed, road_slope):

        c = self.config

        rolling = (
            c.vehicle_mass * c.gravity *
            c.rolling_resistance *
            math.cos(road_slope)
        )

        aerodynamic = (
            0.5 * c.air_density *
            c.drag_coefficient *
            c.frontal_area * speed ** 2
        )

        gradient = (
            c.vehicle_mass * c.gravity *
            math.sin(road_slope)
        )

        return {
            "rolling_force": rolling,
            "aerodynamic_force": aerodynamic,
            "gradient_force": gradient,
            "resistance_force": rolling + aerodynamic + gradient
        }

    def calculate_max_tractive_force(self, speed):

        c = self.config

        # Maximum force allowed by motor torque
        torque_limit = (
            c.max_motor_torque *
            c.gear_ratio *
            c.drivetrain_efficiency /
            c.wheel_radius
        )

        # Maximum force allowed by motor power
        power_limit = (
            c.max_motor_power *
            c.drivetrain_efficiency /
            max(speed, 0.5)
        )

        return min(torque_limit, power_limit)

    def calculate_vehicle_step(
        self, speed, requested_acceleration, road_slope
    ):

        c = self.config

        forces = self.calculate_resistances(
            speed, road_slope
        )

        resistance = forces["resistance_force"]

        max_force = self.calculate_max_tractive_force(speed)

        # Force required to achieve requested acceleration
        requested_force = (
            c.vehicle_mass * requested_acceleration +
            resistance
        )

        # Apply motor force constraints
        tractive_force = max(
            0.0,
            min(requested_force, max_force)
        )

        actual_acceleration = (
            tractive_force - resistance
        ) / c.vehicle_mass

        return {
            **forces,
            "tractive_force": tractive_force,
            "actual_acceleration": actual_acceleration,
            "max_tractive_force": max_force
        }

    def calculate_power(self, tractive_force, speed):

        wheel_power = tractive_force * speed

        motor_power = (
            wheel_power /
            self.config.drivetrain_efficiency
        )

        return {
            "wheel_power": wheel_power,
            "motor_power": motor_power
        }

    def update_speed(self, speed, acceleration, dt):

        return max(
            0.0,
            speed + acceleration * dt
        )
