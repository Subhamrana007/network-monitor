from detection.analyzer import TrafficAnalyzer

analyzer = TrafficAnalyzer(window=10)

print("Testing dynamic TCP SYN severity...")

for i in range(310):

    result = analyzer.analyze(
        source_ip="192.168.1.100",
        protocol="TCP",
        tcp_flags=0x02
    )

    if result["alerts"]:
        print(f"Packet {i + 1}: {result['alerts']}")

print("\nFinal result:")
print(result)