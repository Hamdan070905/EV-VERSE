
import math


class DriveCycleSimulator:

    PROFILES = {
        "CITY": [
            0, 30, 40, 25, 45, 30,
            0, 35, 20, 40, 0, 0
        ],
        "HIGHWAY": [
            0, 40, 70, 90, 100, 100,
            80, 100, 90, 60, 40, 0
        ],
        "UPHILL": [
            0, 25, 40, 50, 60, 60,
            45, 60, 40, 20, 0, 0
        ],
        "DOWNHILL": [
            0, 30, 50, 70, 80, 80,
            65, 80, 60, 40, 20, 0
        ]
    }

    DRIVER_STYLES = {
        "ECO": {
            "response": 0.65,
            "max_acceleration": 0.7
        },
        "NORMAL": {
            "response": 1.0,
            "max_acceleration": 1.2
        },
        "SPORT": {
            "response": 1.5,
            "max_acceleration": 2.0
        }
    }

    TERRAIN_SLOPES = {
        "CITY": 0.0,
        "HIGHWAY": 0.0,
        "UPHILL": 0.08,
        "DOWNHILL": -0.08
    }

    def __init__(self, engine):
        self.engine = engine

    def run(self, profile="CITY", driver_style="NORMAL"):

        profile = profile.upper()
        driver_style = driver_style.upper()

        if profile not in self.PROFILES:
            raise ValueError("Unknown driving profile")

        if driver_style not in self.DRIVER_STYLES:
            raise ValueError("Unknown driver style")

        targets = self.PROFILES[profile]
        driver = self.DRIVER_STYLES[driver_style]
        slope = self.TERRAIN_SLOPES[profile]

        results = []

        dt = self.engine.config.time_step
        steps_per_segment = int(10 / dt)

        for target_kmh in targets:

            target_speed = target_kmh / 3.6

            for _ in range(steps_per_segment):

                speed_error = target_speed - self.engine.speed

                if speed_error > 0.05:

                    acceleration = min(
                        driver["max_acceleration"],
                        speed_error * driver["response"] * 0.35
                    )

                    brake = 0.0

                else:

                    acceleration = 0.0

                    # Desired braking deceleration.
                    # Include downhill gravity compensation.
                    desired_deceleration = max(
                        0.0,
                        -speed_error * driver["response"] * 0.35
                    )

                    downhill_compensation = max(
                        0.0,
                        -self.engine.config.gravity *
                        math.sin(slope)
                    )

                    desired_deceleration += downhill_compensation

                    # Convert requested deceleration to brake input.
                    brake = min(
                        1.0,
                        desired_deceleration /
                        self.engine.config.max_braking_deceleration
                    )

                result = self.engine.step(
                    acceleration=acceleration,
                    road_slope=slope,
                    brake=brake
                )

                results.append(result)

        return results
