
from detection.analyzer import TrafficAnalyzer

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)


def run_scenario(name, count, protocol, flags=None,
                 ip_mode="single", expected_attack=0):

    analyzer = TrafficAnalyzer(window=10)
    detected_alerts = set()

    for i in range(count):

        if ip_mode == "distributed":
            source_ip = f"192.168.1.{i % 10 + 1}"
        else:
            source_ip = "192.168.1.100"

        result = analyzer.analyze(
            source_ip=source_ip,
            protocol=protocol,
            tcp_flags=flags
        )

        for alert in result["alerts"]:
            detected_alerts.add(alert["type"])

    detected = int(bool(detected_alerts))

    status = "PASS" if detected == expected_attack else "FAIL"

    print(f"\nScenario: {name}")
    print(f"Expected: {expected_attack}")
    print(f"Detected: {detected}")
    print(f"Alerts: {sorted(detected_alerts)}")
    print(f"Result: {status}")

    return expected_attack, detected


# 0 = Normal, 1 = Attack

scenarios = [
    ("Normal TCP", 50, "TCP", 0x10, "single", 0),
    ("Normal UDP", 50, "UDP", None, "single", 0),
    ("Low-rate SYN", 80, "TCP", 0x02, "single", 0),
    ("SYN spike", 110, "TCP", 0x02, "single", 1),
    ("Distributed SYN", 110, "TCP", 0x02, "distributed", 1),
    ("Low-rate UDP", 150, "UDP", None, "distributed", 0),
    ("Distributed UDP spike", 210, "UDP", None, "distributed", 1),
    ("Concentrated UDP spike", 210, "UDP", None, "single", 1),
]


y_true = []
y_pred = []

print("\n========== EXPANDED DETECTION EVALUATION ==========")

for scenario in scenarios:

    actual, predicted = run_scenario(*scenario)

    y_true.append(actual)
    y_pred.append(predicted)


print("\n========== FINAL PERFORMANCE ==========")

print("Accuracy:", accuracy_score(y_true, y_pred))

print("Precision:", precision_score(
    y_true, y_pred, zero_division=0
))

print("Recall:", recall_score(
    y_true, y_pred, zero_division=0
))

print("F1 Score:", f1_score(
    y_true, y_pred, zero_division=0
))

print("\nConfusion Matrix:")

print(confusion_matrix(
    y_true, y_pred, labels=[0, 1]
))

print("\nClassification Report:")

print(classification_report(
    y_true,
    y_pred,
    labels=[0, 1],
    target_names=["Normal", "Attack"],
    zero_division=0
))

print("\n========== TESTING COMPLETE ==========")
