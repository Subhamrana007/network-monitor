
from scapy.all import sniff, IP, TCP, UDP, ICMP, get_if_addr
from datetime import datetime
from detection.analyzer import TrafficAnalyzer
import argparse
import csv
import json
from pathlib import Path

INTERFACE = "wlp4s0"
CSV_FILE = Path(__file__).resolve().parents[1] / "data" / "traffic.csv"

analyzer = TrafficAnalyzer(window=10)


def initialize_csv():
    CSV_FILE.parent.mkdir(parents=True, exist_ok=True)

    if not CSV_FILE.exists():
        with open(CSV_FILE, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow([
                "timestamp",
                "source_ip",
                "destination_ip",
                "protocol",
                "packet_size",
                "total_packets",
                "source_packets",
                "alerts"
            ])


def process_packet(packet, local_ip):

    if IP not in packet:
        return

    source_ip = packet[IP].src
    destination_ip = packet[IP].dst

    if destination_ip != local_ip:
        return

    if TCP in packet:
        protocol = "TCP"
    elif UDP in packet:
        protocol = "UDP"
    elif ICMP in packet:
        protocol = "ICMP"
    else:
        protocol = "OTHER"

    packet_size = len(packet)

    tcp_flags = None

    if TCP in packet:
        tcp_flags = int(packet[TCP].flags)

    result = analyzer.analyze(
        source_ip,
        protocol,
        tcp_flags
    )

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    alert_text = json.dumps(result["alerts"])

    with open(CSV_FILE, "a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([
            timestamp,
            source_ip,
            destination_ip,
            protocol,
            packet_size,
            result["total_packets"],
            result["source_packets"],
            alert_text
        ])

    print(
        f"[{timestamp}] {protocol} | "
        f"{source_ip} | "
        f"Packets: {result['total_packets']}"
    )

    for alert in result["alerts"]:
        print(f"[ALERT] {alert}")


def start_capture(interface):

    initialize_csv()
    local_ip = get_if_addr(interface)

    print(f"Monitoring interface: {interface}")
    print(f"Local IP: {local_ip}")
    print(f"Saving traffic to: {CSV_FILE}")
    print("Press CTRL+C to stop.\n")

    sniff(
        iface=interface,
        prn=lambda packet: process_packet(packet, local_ip),
        store=False
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Capture and analyze network traffic.")
    parser.add_argument(
        "--interface",
        default=INTERFACE,
        help="Network interface to monitor (default: %(default)s)",
    )
    args = parser.parse_args()
    try:
        start_capture(args.interface)

    except KeyboardInterrupt:
        print("\nMonitoring stopped.")
