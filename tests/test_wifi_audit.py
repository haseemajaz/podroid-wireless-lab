import unittest
from pathlib import Path

from wifi_audit import parse_airodump_csv, redact_mac, render_markdown


SAMPLE = Path(__file__).resolve().parents[1] / "examples" / "lab-scan-01.csv"


class WifiAuditTests(unittest.TestCase):
    def test_redact_mac_keeps_only_vendor_prefix(self):
        self.assertEqual(redact_mac("02:00:00:aa:bb:cc"), "02:00:00:xx:xx:xx")

    def test_parse_sample_scan(self):
        aps, stations = parse_airodump_csv(SAMPLE.read_text(encoding="utf-8"))
        self.assertEqual(len(aps), 3)
        self.assertEqual(len(stations), 2)
        self.assertEqual(aps[0].essid, "Tetra-Lab-5G")
        self.assertTrue(aps[0].bssid.endswith(":xx:xx:xx"))

    def test_findings_flag_open_and_tkip(self):
        aps, _ = parse_airodump_csv(SAMPLE.read_text(encoding="utf-8"))
        joined = "\n".join(finding for ap in aps for finding in ap.findings)
        self.assertIn("Open network", joined)
        self.assertIn("TKIP", joined)

    def test_report_mentions_manual_wps_check(self):
        aps, stations = parse_airodump_csv(SAMPLE.read_text(encoding="utf-8"))
        report = render_markdown(aps, stations, SAMPLE.name)
        self.assertIn("WPS is disabled", report)
        self.assertIn("Channel 6 has 2 access points", report)


if __name__ == "__main__":
    unittest.main()
