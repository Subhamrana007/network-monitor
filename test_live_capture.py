import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scapy.all import IP, IPv6, TCP

import capture.sniffer as sniffer
from detection.analyzer import TrafficAnalyzer


class LiveCaptureTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.log_path = Path(self.temporary_directory.name) / "traffic.csv"
        self.csv_file_patch = patch.object(sniffer, "CSV_FILE", self.log_path)
        self.csv_file_patch.start()
        self.analyzer_patch = patch.object(sniffer, "analyzer", TrafficAnalyzer())
        self.analyzer_patch.start()
        sniffer.initialize_csv()

    def tearDown(self):
        self.analyzer_patch.stop()
        self.csv_file_patch.stop()
        self.temporary_directory.cleanup()

    def read_rows(self):
        with self.log_path.open(newline="") as file:
            return list(csv.DictReader(file))

    def test_records_ipv4_inbound_and_outbound_direction(self):
        sniffer.process_packet(
            IP(src="192.0.2.10", dst="192.168.1.41") / TCP(flags="S"),
            {"192.168.1.41"},
        )
        sniffer.process_packet(
            IP(src="192.168.1.41", dst="192.0.2.10") / TCP(flags="A"),
            {"192.168.1.41"},
        )

        rows = self.read_rows()
        self.assertEqual([row["direction"] for row in rows], ["INBOUND", "OUTBOUND"])
        self.assertEqual([row["protocol"] for row in rows], ["TCP", "TCP"])

    def test_initializing_capture_discards_old_session_rows(self):
        with self.log_path.open("a", newline="") as file:
            file.write("old session row\n")

        sniffer.initialize_csv()

        self.assertEqual(self.read_rows(), [])

    def test_records_ipv6_inbound_direction(self):
        sniffer.process_packet(
            IPv6(src="2001:db8::2", dst="2001:db8::1") / TCP(flags="S"),
            {"2001:db8::1"},
        )

        rows = self.read_rows()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["direction"], "INBOUND")
        self.assertEqual(rows[0]["source_ip"], "2001:db8::2")


if __name__ == "__main__":
    unittest.main()
