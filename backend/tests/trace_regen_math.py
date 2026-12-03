from simulation.engine import EVSimulationEngine
eng = EVSimulationEngine()

# First drive 10 seconds to get some speed
for _ in range(100):
    eng.step(acceleration=0.5, road_slope=0.0, brake=0.0)

soc_before = eng.battery.soc
energy_before = eng.battery.energy_remaining
total_regen_integrated = 0.0

# Downhill braking for 75 seconds (750 steps)
for _ in range(750):
    t = eng.step(acceleration=0.0, road_slope=-0.10, brake=0.4)
    # Check battery power
    p_bat_kw = t["battery_power_kw"]
    if p_bat_kw < 0:
        total_regen_integrated += (-p_bat_kw) * 0.1 / 3600.0

soc_after = eng.battery.soc
energy_after = eng.battery.energy_remaining

print(f"SOC Before: {soc_before:.4f}% | Energy Before: {energy_before:.4f} kWh")
print(f"SOC After: {soc_after:.4f}% | Energy After: {energy_after:.4f} kWh")
print(f"Delta SOC: {soc_after - soc_before:.4f}%")
print(f"Delta Battery Energy: {energy_after - energy_before:.4f} kWh")
print(f"Total Integrated Regen at Battery Terminals: {total_regen_integrated:.4f} kWh")
print(f"Ratio (Delta Battery Energy / Terminal Regen): {(energy_after - energy_before) / total_regen_integrated:.4f}")
