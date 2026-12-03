
from config import EVConfig
from simulation.vehicle_dynamics import VehicleDynamics
from simulation.motor_model import MotorModel
from simulation.battery_model import BatteryModel
from simulation.motor_thermal_model import MotorThermalModel
from simulation.thermal_manager import ThermalManager


class EVSimulationEngine:

    def __init__(self, config=None):

        self.config = config or EVConfig()
        self.config.validate()

        self.vehicle = VehicleDynamics(self.config)
        self.motor = MotorModel(self.config)
        self.battery = BatteryModel(self.config)

        # Thermal management components
        self.motor_thermal = MotorThermalModel(self.config)

        self.thermal_manager = ThermalManager(
            self.config,
            self.battery,
            self.motor_thermal
        )

        # Vehicle state
        self.speed = 0.0
        self.time = 0.0
        self.distance = 0.0
        self.total_energy_consumed = 0.0
        self.total_energy_regenerated = 0.0

    def step(self, acceleration=1.0, road_slope=0.0, brake=0.0):

        c = self.config
        dt = c.time_step

        if not 0.0 <= brake <= 1.0:
            raise ValueError("Brake input must be between 0 and 1")

        # Get current motor thermal power availability.
        motor_derating_factor = (
            self.motor_thermal.get_power_factor()
        )

        # Calculate vehicle forces.
        forces = self.vehicle.calculate_vehicle_step(
            self.speed,
            acceleration,
            road_slope
        )

        resistance = forces["resistance_force"]

        regenerative_force = 0.0
        friction_brake_force = 0.0
        electrical_power = 0.0

        # ==========================================
        # REGENERATIVE BRAKING
        # ==========================================

        if brake > 0:

            requested_braking_force = (
                c.vehicle_mass *
                c.max_braking_deceleration *
                brake
            )

            regen_torque_limit = (
                c.max_motor_torque *
                c.gear_ratio /
                (c.wheel_radius * c.drivetrain_efficiency)
            ) * motor_derating_factor

            charge_power_limit = (
                self.battery.get_max_charge_power()
            )

            efficiency = (
                c.drivetrain_efficiency *
                c.motor_efficiency
            )

            if self.speed > 0.5:

                regen_power_force_limit = (
                    charge_power_limit *
                    motor_derating_factor /
                    (self.speed * efficiency)
                )

            else:
                regen_power_force_limit = 0.0

            # Apply motor and battery regenerative limits.
            regenerative_force = min(
                requested_braking_force,
                regen_torque_limit,
                regen_power_force_limit
            )

            # Friction brakes provide the remaining force.
            friction_brake_force = max(
                0.0,
                requested_braking_force - regenerative_force
            )

            actual_acceleration = (
                -requested_braking_force - resistance
            ) / c.vehicle_mass

            # Negative electrical power represents charging.
            electrical_power = -(
                regenerative_force *
                self.speed *
                efficiency
            )

            motor_state = self.motor.calculate_motor_state(
                self.speed,
                regenerative_force
            )

            motor_state["motor_torque"] = -(
                regenerative_force *
                c.wheel_radius *
                c.drivetrain_efficiency /
                c.gear_ratio
            )

            motor_state["motor_power"] = -(
                regenerative_force *
                self.speed *
                c.drivetrain_efficiency
            )

        # ==========================================
        # BATTERY-LIMITED PROPULSION
        # ==========================================

        else:

            max_battery_power = (
                self.battery.get_max_discharge_power()
            )

            propulsion_efficiency = (
                c.motor_efficiency *
                c.drivetrain_efficiency
            )

            # Limit wheel power according to:
            # Battery power and motor temperature.
            max_wheel_power = (
                max_battery_power *
                propulsion_efficiency *
                motor_derating_factor
            )

            battery_force_limit = (
                max_wheel_power /
                max(self.speed, 0.5)
            )

            permitted_force = min(
                forces["tractive_force"],
                battery_force_limit
            )

            actual_acceleration = (
                permitted_force - resistance
            ) / c.vehicle_mass

            forces["tractive_force"] = permitted_force

            motor_state = self.motor.calculate_motor_state(
                self.speed,
                permitted_force
            )

            electrical_power = (
                motor_state["motor_power"] /
                c.motor_efficiency
            )

        # ==========================================
        # THERMAL MANAGEMENT
        # ==========================================

        thermal_state = self.thermal_manager.update(
            motor_power=motor_state["motor_power"],
            dt=dt
        )

        # ==========================================
        # BATTERY UPDATE WITH ACTIVE COOLING
        # ==========================================

        battery_state = self.battery.update_battery(
            electrical_power,
            dt,
            cooling_level=thermal_state["battery_cooling_level"]
        )

        # ==========================================
        # VEHICLE MOVEMENT
        # ==========================================

        old_speed = self.speed

        self.speed = self.vehicle.update_speed(
            self.speed,
            actual_acceleration,
            dt
        )

        average_speed = (
            old_speed + self.speed
        ) / 2

        self.distance += average_speed * dt
        self.time += dt

        # Net battery energy consumed.
        self.total_energy_consumed = (
            c.battery_capacity * c.initial_soc / 100
            - self.battery.energy_remaining
        )

        # Monotonically accumulated regenerative energy at battery terminals (kWh)
        if electrical_power < 0:
            self.total_energy_regenerated += (-electrical_power * dt) / 3600000.0

        # ==========================================
        # FINAL THERMAL STATUS
        # ==========================================

        battery_temperature = battery_state[
            "battery_temperature"
        ]

        motor_temperature = self.motor_thermal.temperature

        if (
            battery_temperature >= c.battery_cutoff_temperature
            or motor_temperature >= c.motor_cutoff_temperature
        ):
            thermal_status = "CRITICAL"

        elif (
            battery_temperature >= c.battery_derating_temperature
            or motor_temperature >= c.motor_derating_temperature
        ):
            thermal_status = "WARNING"

        else:
            thermal_status = "NORMAL"

        # ==========================================
        # RETURN LIVE TELEMETRY
        # ==========================================

        return {

            "time": round(self.time, 2),

            "speed_kmh": round(
                self.speed * 3.6, 2
            ),

            "acceleration": round(
                actual_acceleration, 3
            ),

            "distance_km": round(
                self.distance / 1000, 4
            ),

            "tractive_force": round(
                forces["tractive_force"], 2
            ),

            "regenerative_force": round(
                regenerative_force, 2
            ),

            "friction_brake_force": round(
                friction_brake_force, 2
            ),

            "motor_rpm": round(
                motor_state["motor_rpm"], 2
            ),

            "motor_torque": round(
                motor_state["motor_torque"], 2
            ),

            "motor_power_kw": round(
                motor_state["motor_power"] / 1000, 2
            ),

            "motor_temperature": round(
                motor_temperature, 2
            ),

            "motor_power_factor": round(
                self.motor_thermal.get_power_factor(), 3
            ),

            "motor_thermal_status": (
                self.motor_thermal.get_status()
            ),

            "battery_current": round(
                battery_state["battery_current"], 2
            ),

            "battery_voltage": round(
                battery_state["battery_voltage"], 2
            ),

            "battery_power_kw": round(
                battery_state["battery_power"] / 1000, 2
            ),

            "battery_soc": round(
                battery_state["battery_soc"], 2
            ),

            "battery_energy_kwh": round(
                battery_state["battery_energy"], 3
            ),

            "battery_temperature": round(
                battery_state["battery_temperature"], 2
            ),

            "battery_soh": round(
                battery_state["battery_soh"], 5
            ),

            "battery_cooling_level": (
                thermal_state["battery_cooling_level"]
            ),

            "motor_cooling_level": (
                thermal_state["motor_cooling_level"]
            ),

            "battery_thermal_status": (
                thermal_state["battery_thermal_status"]
            ),

            "thermal_status": thermal_status,

            "energy_consumed_kwh": round(
                self.total_energy_consumed, 4
            ),

            "regenerative_energy_kwh": round(
                self.total_energy_regenerated, 4
            )
        }

    def run(
        self,
        duration=60,
        acceleration=1.0,
        road_slope=0.0,
        brake=0.0
    ):

        results = []

        steps = int(
            duration / self.config.time_step
        )

        for _ in range(steps):

            results.append(
                self.step(
                    acceleration=acceleration,
                    road_slope=road_slope,
                    brake=brake
                )
            )

        return results
