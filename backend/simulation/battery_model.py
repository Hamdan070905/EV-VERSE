
class BatteryModel:

    def __init__(self, config):
        self.config = config

        self.soc = config.initial_soc
        self.temperature = config.initial_battery_temperature
        self.soh = 100.0

        self.nominal_capacity = config.battery_capacity
        self.effective_capacity = self.nominal_capacity

        self.energy_remaining = (
            self.effective_capacity * self.soc / 100
        )

        self.total_energy_throughput = 0.0

    def get_open_circuit_voltage(self):
        # Simplified SOC-dependent voltage model.
        soc_fraction = self.soc / 100

        voltage = self.config.battery_voltage * (
            0.90 + 0.10 * soc_fraction
        )

        return max(
            self.config.min_battery_voltage,
            min(self.config.max_battery_voltage, voltage)
        )

    def get_temperature_factor(self):
        c = self.config

        if self.temperature >= c.battery_cutoff_temperature:
            return 0.0

        if self.temperature <= c.battery_derating_temperature:
            return 1.0

        return (
            (c.battery_cutoff_temperature - self.temperature) /
            (c.battery_cutoff_temperature -
             c.battery_derating_temperature)
        )

    def get_max_discharge_current(self):
        if self.soc <= self.config.min_soc:
            return 0.0

        return (
            self.config.max_discharge_current *
            self.get_temperature_factor()
        )

    def get_max_charge_current(self):
        c = self.config

        if self.soc >= c.max_soc or self.temperature >= c.battery_cutoff_temperature:
            return 0.0

        # Simplified charging protection at low temperature.
        if self.temperature < 0:
            return 0.0

        temperature_factor = self.get_temperature_factor()

        # Reduce charging current near full SOC.
        if self.soc > 90:
            soc_factor = max(0.0, (100 - self.soc) / 10)
        else:
            soc_factor = 1.0

        return (
            c.max_charge_current *
            temperature_factor *
            soc_factor
        )

    def get_max_discharge_power(self):
        voltage = self.get_open_circuit_voltage()
        current = self.get_max_discharge_current()
        resistance = self.config.battery_internal_resistance

        terminal_voltage = voltage - current * resistance

        return max(0.0, terminal_voltage * current)

    def get_max_charge_power(self):
        voltage = self.get_open_circuit_voltage()
        current = self.get_max_charge_current()
        resistance = self.config.battery_internal_resistance

        terminal_voltage = voltage + current * resistance

        return max(0.0, terminal_voltage * current)

    def calculate_current(self, electrical_power):
        """
        Positive electrical power = battery discharge.
        Negative electrical power = battery charging.
        """

        if abs(electrical_power) < 1e-9:
            return 0.0

        voltage = self.get_open_circuit_voltage()
        resistance = self.config.battery_internal_resistance

        if resistance == 0:
            return electrical_power / voltage

        discriminant = (
            voltage ** 2 -
            4 * resistance * electrical_power
        )

        discriminant = max(0.0, discriminant)

        return (
            2 * electrical_power /
            (voltage + discriminant ** 0.5)
        )

    def update_battery(self, electrical_power, dt, cooling_level=0.0):
        c = self.config

        if dt <= 0:
            raise ValueError("Time step must be positive")

        if not 0.0 <= cooling_level <= 1.0:
            raise ValueError("Cooling level must be between 0 and 1")

        requested_power = electrical_power

        # Apply battery charge/discharge power limits.
        if requested_power >= 0:
            accepted_power = min(
                requested_power,
                self.get_max_discharge_power()
            )
        else:
            accepted_power = -min(
                abs(requested_power),
                self.get_max_charge_power()
            )

        current = self.calculate_current(accepted_power)

        # Apply current limits as an additional safety check.
        if current > self.get_max_discharge_current():
            current = self.get_max_discharge_current()

        if current < -self.get_max_charge_current():
            current = -self.get_max_charge_current()

        # Calculate terminal voltage using the battery's
        # internal resistance.
        open_circuit_voltage = self.get_open_circuit_voltage()

        terminal_voltage = (
            open_circuit_voltage -
            current * c.battery_internal_resistance
        )

        terminal_voltage = max(
            c.min_battery_voltage,
            min(c.max_battery_voltage, terminal_voltage)
        )

        actual_power = terminal_voltage * current

        # Chemical energy change includes internal resistive loss.
        chemical_power = (
            open_circuit_voltage * current
        )

        energy_change = (
            chemical_power * dt / 3600000
        )

        previous_energy = self.energy_remaining

        minimum_energy = (
            self.effective_capacity * c.min_soc / 100
        )

        maximum_energy = (
            self.effective_capacity * c.max_soc / 100
        )

        self.energy_remaining = max(
            minimum_energy,
            min(
                maximum_energy,
                self.energy_remaining - energy_change
            )
        )

        actual_energy_change = (
            previous_energy - self.energy_remaining
        )

        # Update SOC.
        self.soc = (
            self.energy_remaining /
            self.effective_capacity
        ) * 100

        # Battery heating from internal resistance.
        heat_loss = (
            current ** 2 *
            c.battery_internal_resistance
        )

        natural_cooling = max(
            0.0,
            c.cooling_coefficient *
            (self.temperature - c.ambient_temperature)
        )

        active_cooling = (
            cooling_level * c.battery_cooling_max_power
        )

        cooling_loss = natural_cooling + active_cooling

        temperature_change = (
            (heat_loss - cooling_loss) *
            dt / c.battery_thermal_capacity
        )

        self.temperature += temperature_change

        # Track total energy throughput for simplified ageing.
        throughput = abs(actual_energy_change)

        self.total_energy_throughput += throughput

        self.soh = max(
            0.0,
            self.soh -
            throughput * c.soh_loss_per_kwh
        )

        # Effective battery capacity decreases with SOH.
        self.effective_capacity = (
            self.nominal_capacity * self.soh / 100
        )

        return {
            "battery_current": current,
            "battery_voltage": terminal_voltage,
            "open_circuit_voltage": open_circuit_voltage,
            "battery_power": actual_power,
            "requested_power": requested_power,
            "accepted_power": actual_power,
            "battery_soc": self.soc,
            "battery_energy": self.energy_remaining,
            "battery_temperature": self.temperature,
            "battery_heat_loss": heat_loss,
            "battery_soh": self.soh,
            "effective_capacity": self.effective_capacity,
            "energy_throughput": self.total_energy_throughput,
            "power_limited": abs(
                actual_power - requested_power
            ) > 1.0
        }
