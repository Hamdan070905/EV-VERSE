
from config import EVConfig
from simulation.engine import EVSimulationEngine
from diagnostics.fault_detector import EVFaultDetector


def print_result(title, result):

    print("\n" + "=" * 45)
    print(title)
    print("=" * 45)

    print("AI Prediction:", result["ai_prediction"])
    print("Anomaly Probability:", result["anomaly_probability"], "%")
    print("Overall Status:", result["overall_status"])
    print("Fault Count:", result["fault_count"])

    if result["faults"]:

        for fault in result["faults"]:
            print("\nFault:", fault["type"])
            print("Severity:", fault["severity"])
            print("Message:", fault["message"])

    else:
        print("No faults detected.")


def main():

    detector = EVFaultDetector()

    # TEST 1: Actual EV simulation telemetry
    engine = EVSimulationEngine(EVConfig())

    normal_telemetry = engine.step(
        acceleration=0.5
    )

    normal_result = detector.analyze(
        normal_telemetry
    )

    print_result(
        "TEST 1: NORMAL EV OPERATION",
        normal_result
    )

    # TEST 2: Battery overheating
    overheating = normal_telemetry.copy()
    overheating["battery_temperature"] = 75

    result = detector.analyze(overheating)

    print_result(
        "TEST 2: BATTERY OVERHEATING",
        result
    )

    # TEST 3: Low battery voltage
    low_voltage = normal_telemetry.copy()
    low_voltage["battery_voltage"] = 295

    result = detector.analyze(low_voltage)

    print_result(
        "TEST 3: LOW BATTERY VOLTAGE",
        result
    )

    # TEST 4: Excessive battery current
    overcurrent = normal_telemetry.copy()
    overcurrent["battery_current"] = 650

    result = detector.analyze(overcurrent)

    print_result(
        "TEST 4: BATTERY OVERCURRENT",
        result
    )

    # TEST 5: Motor overpower
    motor_fault = normal_telemetry.copy()
    motor_fault["motor_power_kw"] = 190

    result = detector.analyze(motor_fault)

    print_result(
        "TEST 5: MOTOR OVERPOWER",
        result
    )


if __name__ == "__main__":
    main()
