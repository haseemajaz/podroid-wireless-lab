import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class SimulationAssetTests(unittest.TestCase):
    def read(self, relative):
        return (ROOT / relative).read_text(encoding="utf-8")

    def test_alpine_xfce_guest_is_localhost_only(self):
        dockerfile = self.read("guest-simulation/Dockerfile.alpine-xfce")
        compose = self.read("guest-simulation/docker-compose.yml")
        entrypoint = self.read("guest-simulation/entrypoint.sh")
        self.assertIn("FROM alpine:", dockerfile)
        self.assertIn("xfce4", dockerfile)
        self.assertIn("x11vnc", dockerfile)
        self.assertIn("novnc", dockerfile)
        self.assertIn("127.0.0.1:6080:6080", compose)
        self.assertIn("127.0.0.1:5900:5900", compose)
        self.assertNotIn("0.0.0.0:6080", compose)
        self.assertIn("SIMULATED GUEST", entrypoint)
        self.assertIn("no Android, no physical phone", entrypoint)

    def test_hwsim_configs_match(self):
        hostapd = self.read("examples/hwsim/hostapd-wpa2.conf")
        supplicant = self.read("examples/hwsim/wpa_supplicant-lab.conf")
        guide = self.read("docs/mac80211-hwsim-virtual-radio.md")
        script = self.read("scripts/hwsim-lab.sh")
        self.assertIn("ssid=Tetra-Hwsim-Lab", hostapd)
        self.assertIn("wpa=2", hostapd)
        self.assertIn('ssid="Tetra-Hwsim-Lab"', supplicant)
        self.assertIn("change-this-lab-passphrase", hostapd)
        self.assertIn("change-this-lab-passphrase", supplicant)
        self.assertIn("does not simulate radio range", guide)
        self.assertIn("HWSIM_LAB_CONFIRM=own-lab", script)
        self.assertIn("Refusing to change the system", script)

    def test_no_em_dash_in_new_public_docs(self):
        for relative in [
            "guest-simulation/README.md",
            "docs/alpine-xfce-guest-simulation.md",
            "docs/mac80211-hwsim-virtual-radio.md",
            "examples/hwsim/README.md",
        ]:
            self.assertNotIn("\u2014", self.read(relative), relative)


if __name__ == "__main__":
    unittest.main()
