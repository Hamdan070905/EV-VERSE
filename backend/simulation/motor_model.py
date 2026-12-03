
import math


class MotorModel:

    def __init__(self, config):
        self.config = config

    def calculate_motor_state(self, speed, tractive_force):

        c = self.config

        wheel_rpm = (
            speed / (2 * math.pi * c.wheel_radius)
        ) * 60

        motor_rpm = wheel_rpm * c.gear_ratio

        # Motor torque derived from wheel tractive force
        motor_torque = (
            tractive_force * c.wheel_radius /
            (c.gear_ratio * c.drivetrain_efficiency)
        )

        motor_torque = min(
            motor_torque,
            c.max_motor_torque
        )

        angular_velocity = motor_rpm * 2 * math.pi / 60

        motor_power = motor_torque * angular_velocity

        motor_power = min(
            motor_power,
            c.max_motor_power
        )

        wheel_power = (
            tractive_force * speed
        )

        return {
            "motor_rpm": motor_rpm,
            "motor_torque": motor_torque,
            "motor_power": motor_power,
            "wheel_power": wheel_power,
            "motor_efficiency": c.motor_efficiency
        }
