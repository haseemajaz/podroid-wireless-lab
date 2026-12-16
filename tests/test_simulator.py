import tempfile
import unittest
from pathlib import Path

from simulator import SCENARIOS, build_scan_csv, build_timeline, write_simulation
from wifi_audit import parse_airodump_csv


class SimulatorTests(unittest.TestCase):
    def test_all_scenarios_parse(self):
        for scenario in SCENARIOS:
            aps, stations = parse_airodump_csv(build_scan_csv(scenario))
            self.assertGreaterEqual(len(aps), 2, scenario)
            self.assertGreaterEqual(len(stations), 2, scenario)

    def test_timeline_is_labelled_simulated(self):
        timeline = build_timeline("small-office")
        self.assertTrue(all("SIMULATED" in item["event"] for item in timeline[:-1]))

    def test_write_simulation_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            files = write_simulation("cafe-guest", Path(tmp))
            for path in files.values():
                self.assertTrue(path.is_file(), path)
            dashboard = files["dashboard_html"].read_text(encoding="utf-8")
            self.assertIn("SIMULATED, NO PHYSICAL DEVICE", dashboard)
            self.assertIn("Cafe-Guest", dashboard)


if __name__ == "__main__":
    unittest.main()
