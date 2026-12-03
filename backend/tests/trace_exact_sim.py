from simulation.engine import EVSimulationEngine
eng = EVSimulationEngine()

phases = [
    (750, 0.5, 0.0, 0.0),
    (750, 0.85, 0.0, 0.0),
    (750, 0.70, 0.0, 0.12),
    (750, 0.0, 0.40, -0.10),
]

step_count = 0
phase_idx = 1
total_regen_integrated = 0.0

for steps, accel, brake, slope in phases:
    print(f"--- Starting Phase {phase_idx} ---")
    soc_start = eng.battery.soc
    energy_start = eng.battery.energy_remaining
    regen_phase = 0.0
    for _ in range(steps):
        t = eng.step(acceleration=accel, road_slope=slope, brake=brake)
        p_bat = t["battery_power_kw"]
        if p_bat < 0:
            e_step = (-p_bat) * 0.1 / 3600.0
            regen_phase += e_step
            total_regen_integrated += e_step
    soc_end = eng.battery.soc
    energy_end = eng.battery.energy_remaining
    print(f"Phase {phase_idx} End: Speed: {t['speed_kmh']} km/h | SoC: {soc_start:.2f}% -> {soc_end:.2f}% (dSOC: {soc_end - soc_start:+.2f}%)")
    print(f"  dEnergy: {energy_end - energy_start:+.4f} kWh | Regen in phase: {regen_phase:.4f} kWh")
    phase_idx += 1

print(f"Total Simulation Integrated Regen: {total_regen_integrated:.4f} kWh")
