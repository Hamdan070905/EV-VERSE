
from simulation.engine import EVSimulationEngine


def main():

    ev = EVSimulationEngine()

    print("\n===================================")
    print("       EVVERSE SIMULATION")
    print("===================================")

    print("Starting Battery SOC:", ev.battery.soc, "%")

    results = ev.run(
        duration=60,
        acceleration=1.0,
        road_slope=0.0
    )

    print("\nSIMULATION COMPLETED\n")

    final = results[-1]

    for key, value in final.items():
        print(f"{key}: {value}")

    print("\n===================================")


if __name__ == "__main__":
    main()
