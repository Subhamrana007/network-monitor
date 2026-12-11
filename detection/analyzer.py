from collections import defaultdict, deque
import time


class TrafficAnalyzer:

    def __init__(self, window=10):

        self.window = window
        self.traffic = deque()
        self.source_counts = defaultdict(int)

        self.syn_traffic = deque()
        self.udp_traffic = deque()

        self.total_threshold = 1000
        self.source_threshold = 200
        self.syn_threshold = 100
        self.udp_threshold = 200

        self.active_alerts = {}

    def get_severity(self, alert_type):

        if alert_type == "HIGH SOURCE TRAFFIC":
            count = max(self.source_counts.values(), default=0)
            threshold = self.source_threshold

        elif alert_type == "HIGH SYN TRAFFIC":
            count = len(self.syn_traffic)
            threshold = self.syn_threshold

        elif alert_type == "HIGH UDP TRAFFIC":
            count = len(self.udp_traffic)
            threshold = self.udp_threshold

        elif alert_type == "HIGH TOTAL TRAFFIC":
            count = len(self.traffic)
            threshold = self.total_threshold

        else:
            return "UNKNOWN"

        ratio = count / threshold

        if ratio >= 3:
            return "HIGH"
        elif ratio >= 2:
            return "MEDIUM"
        else:
            return "LOW"

    def analyze(self, source_ip, protocol=None, tcp_flags=None):

        current_time = time.monotonic()

        self.traffic.append((current_time, source_ip))
        self.source_counts[source_ip] += 1

        alerts = []

        # Remove expired traffic
        while (
            self.traffic
            and current_time - self.traffic[0][0] > self.window
        ):

            old_time, old_ip = self.traffic.popleft()
            self.source_counts[old_ip] -= 1

            if self.source_counts[old_ip] <= 0:
                del self.source_counts[old_ip]

        # Track TCP SYN packets
        if protocol == "TCP" and tcp_flags is not None:

            if tcp_flags & 0x02 and not tcp_flags & 0x10:
                self.syn_traffic.append(current_time)

        # Track UDP packets
        if protocol == "UDP":
            self.udp_traffic.append(current_time)

        # Remove expired SYN packets
        while (
            self.syn_traffic
            and current_time - self.syn_traffic[0] > self.window
        ):
            self.syn_traffic.popleft()

        # Remove expired UDP packets
        while (
            self.udp_traffic
            and current_time - self.udp_traffic[0] > self.window
        ):
            self.udp_traffic.popleft()

        total_packets = len(self.traffic)
        source_packets = self.source_counts[source_ip]

        conditions = {
            "HIGH SOURCE TRAFFIC": source_packets > self.source_threshold,
            "HIGH SYN TRAFFIC": len(self.syn_traffic) > self.syn_threshold,
            "HIGH UDP TRAFFIC": len(self.udp_traffic) > self.udp_threshold,
            "HIGH TOTAL TRAFFIC": total_packets > self.total_threshold,
        }

        for alert_type, triggered in conditions.items():

            if triggered:

                severity = self.get_severity(alert_type)

                previous_severity = self.active_alerts.get(alert_type)

                if previous_severity != severity:

                    alerts.append({
                        "type": alert_type,
                        "severity": severity
                    })

                    self.active_alerts[alert_type] = severity

            else:
                self.active_alerts.pop(alert_type, None)

        return {
            "total_packets": total_packets,
            "source_packets": source_packets,
            "syn_packets": len(self.syn_traffic),
            "udp_packets": len(self.udp_traffic),
            "alerts": alerts
        }