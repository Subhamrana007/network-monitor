
from detection.analyzer import TrafficAnalyzer

print("\n===== TEST 1: NORMAL TRAFFIC =====")

analyzer = TrafficAnalyzer(window=10)

for i in range(50):
    result = analyzer.analyze(
        source_ip=f"192.168.1.{i % 10 + 1}",
        protocol="TCP",
        tcp_flags=0x10
    )

print("Normal traffic alerts:", result["alerts"])


print("\n===== TEST 2: TCP SYN SPIKE =====")

analyzer = TrafficAnalyzer(window=10)

for i in range(110):

    result = analyzer.analyze(
        source_ip="192.168.1.100",
        protocol="TCP",
        tcp_flags=0x02
    )

    if result["alerts"]:
        print("Detection:", result["alerts"])


print("\n===== TEST 3: UDP SPIKE =====")

analyzer = TrafficAnalyzer(window=10)

for i in range(210):

    result = analyzer.analyze(
        source_ip=f"192.168.1.{i % 250 + 1}",
        protocol="UDP"
    )

    if result["alerts"]:
        print("Detection:", result["alerts"])


print("\n===== TESTING COMPLETE =====")
