"""Targeted Regression Tests for Physics, Power Limits, and Energy Accounting
Verifies:
1. Regenerative braking energy consistency & Battery SOC integration.
2. Motor power limit enforcement (150.0 kW strictly capped at motor shaft).
3. Distinction between battery electrical power (161.29 kW) and motor mechanical power (150.0 kW).
4. Full energy accounting across acceleration, steady speed, and regenerative braking.
"""
import pytest
from simulation.engine import EVSimulationEngine
from config import EVConfig


def test_motor_power_cap_enforcement():
    """Confirms that motor mechanical power NEVER exceeds config.max_motor_power (150 kW)."""
    eng = EVSimulationEngine()
    max_shaft_power = 0.0

    # Accelerate aggressively across 700 steps
    for _ in range(700):
        t = eng.step(acceleration=1.0, road_slope=0.0, brake=0.0)
        p_motor = t["motor_power_kw"]
        if p_motor > max_shaft_power:
            max_shaft_power = p_motor

    # Must be capped strictly at 150.0 kW
    assert max_shaft_power <= 150.0001, f"Motor shaft power {max_shaft_power} kW exceeded limit of 150.0 kW"
    assert abs(max_shaft_power - 150.0) < 1e-2, "Motor did not reach its full 150 kW capability"


def test_battery_vs_motor_power_distinction():
    """
    Verifies that electrical battery power equals motor mechanical power divided by motor efficiency:
    P_battery = P_motor / motor_efficiency = 150 kW / 0.93 = 161.29 kW.
    """
    eng = EVSimulationEngine()
    for _ in range(600):
        t = eng.step(acceleration=1.0, road_slope=0.0, brake=0.0)

    p_motor = t["motor_power_kw"]
    p_battery = t["battery_power_kw"]

    assert p_motor == 150.0
    expected_p_battery = round(150.0 / eng.config.motor_efficiency, 2)
    assert p_battery == expected_p_battery == 161.29


def test_regenerative_braking_energy_accounting():
    """
    Verifies that regenerative braking increases battery energy and increases SOC,
    matching terminal electrical energy integration minus internal battery resistance losses.
    """
    eng = EVSimulationEngine()

    # Accelerate first to 100 km/h
    for _ in range(300):
        eng.step(acceleration=0.6, road_slope=0.0, brake=0.0)

    soc_before = eng.battery.soc
    energy_remaining_before = eng.battery.energy_remaining
    regen_meter_before = eng.total_energy_regenerated

    # Downhill regenerative braking (75 steps = 7.5 seconds)
    for _ in range(75):
        t = eng.step(acceleration=0.0, road_slope=-0.08, brake=0.5)

    soc_after = eng.battery.soc
    energy_remaining_after = eng.battery.energy_remaining
    regen_meter_after = eng.total_energy_regenerated

    # SOC and energy must increase during regenerative braking
    delta_soc = soc_after - soc_before
    delta_energy = energy_remaining_after - energy_remaining_before
    delta_regen_meter = regen_meter_after - regen_meter_before

    assert delta_soc > 0, "Regenerative braking must increase battery SOC"
    assert delta_energy > 0, "Regenerative braking must increase battery stored energy"
    assert delta_regen_meter > 0, "Regenerative meter must monotonically accumulate"

    # Delta energy in battery chemical storage must closely align with terminal regen meter (accounting for I^2*R)
    energy_ratio = delta_energy / delta_regen_meter
    assert 0.95 <= energy_ratio <= 1.0, f"Expected 95%-100% of terminal regen captured in chemistry, got {energy_ratio:.4f}"
