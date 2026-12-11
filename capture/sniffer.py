
from scapy.all import sniff, IP, IPv6, TCP, UDP, ICMP, conf, get_if_addr
from datetime import datetime
from detection.analyzer import TrafficAnalyzer
import argparse
import csv
import json
from pathlib import Path

INTERFACE = "wlp4s0"
CSV_FILE = Path(__file__).resolve().parents[1] / "data" / "traffic_live.csv"
CSV_COLUMNS = [
    "timestamp",
    "source_ip",
    "destination_ip",
    "protocol",
    "packet_size",
    "total_packets",
    "source_packets",
    "alerts",
    "direction",
]

analyzer = TrafficAnalyzer(window=10)


def initialize_csv():
    CSV_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(CSV_FILE, "w", newline="") as file:
        csv.writer(file).writerow(CSV_COLUMNS)


def process_packet(packet, local_addresses):

    if IP in packet:
        source_ip = packet[IP].src
        destination_ip = packet[IP].dst
    elif IPv6 in packet:
        source_ip = packet[IPv6].src
        destination_ip = packet[IPv6].dst
    else:
        return

    if isinstance(local_addresses, str):
        local_addresses = {local_addresses}

    if source_ip in local_addresses:
        direction = "OUTBOUND"
    elif destination_ip in local_addresses:
        direction = "INBOUND"
    else:
        return

    if TCP in packet:
        protocol = "TCP"
    elif UDP in packet:
        protocol = "UDP"
    elif ICMP in packet or (
        IPv6 in packet and packet[IPv6].nh == 58
    ):
        protocol = "ICMP"
    else:
        protocol = "OTHER"

    packet_size = len(packet)

    tcp_flags = None

    if TCP in packet:
        tcp_flags = int(packet[TCP].flags)

    result = analyzer.analyze(source_ip, protocol, tcp_flags)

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
            alert_text,
            direction,
        ])

    print(
        f"[{timestamp}] {protocol} | "
        f"{direction} | {source_ip} -> {destination_ip} | "
        f"Packets: {result['total_packets']}"
    )

    for alert in result["alerts"]:
        print(f"[ALERT] {alert}")


def start_capture(interface):

    initialize_csv()
    local_addresses = set()
    local_ipv4 = get_if_addr(interface)
    if local_ipv4 and local_ipv4 != "0.0.0.0":
        local_addresses.add(local_ipv4)

    device = conf.ifaces.dev_from_name(interface)
    local_addresses.update(device.ips.get(6, []))

    if not local_addresses:
        raise RuntimeError(
            f"Interface {interface!r} has no IP address to identify local traffic."
        )

    print(f"Monitoring interface: {interface}")
    print(f"Local IP addresses: {', '.join(sorted(local_addresses))}")
    print("Capturing IPv4 and IPv6 packets to and from this interface.")
    print(f"Saving traffic to: {CSV_FILE}")
    print("Press CTRL+C to stop.\n")

    sniff(
        iface=interface,
        prn=lambda packet: process_packet(packet, local_addresses),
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
