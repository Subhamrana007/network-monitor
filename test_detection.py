from detection.analyzer import TrafficAnalyzer

analyzer = TrafficAnalyzer(window=10)

test_ip = "192.168.1.100"

print("Testing DDoS detection...")

for i in range(205):
    result = analyzer.analyze(test_ip)

    if result["alerts"]:
        print(f"Packet {i + 1}: {result['alerts']}")

print("\nFinal result:")
print(result)
