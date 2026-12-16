# Simulation Without a Physical Phone

Yes. We can simulate most of the learning, reporting, demo, and GitHub work without a physical mobile device. The key is to label what is simulated and what still needs real hardware proof.

## Level 1: Data and dashboard simulator, built in this repo

Run:

```bash
python3 simulator.py --list
python3 simulator.py --scenario small-office --out-dir simulated-output
python3 simulator.py --scenario cafe-guest --out-dir simulated-output
python3 -m unittest discover -s tests
```

Outputs:
- Simulated airodump-style CSV scan
- Defensive Markdown report
- JSON timeline of the simulated Podroid, Alpine, Xfce, and USB adapter steps
- Standalone HTML dashboard with a phone frame and terminal view

Good for:
- GitHub README demos
- LinkedIn and blog screenshots, clearly labelled simulated
- Teaching Wi-Fi findings and fixes
- Testing the report generator in GitHub Actions
- Preparing a Tetra Wi-Fi audit sample report

Not proof of:
- Podroid running on a real phone
- USB passthrough working
- A real adapter entering monitor mode
- Battery, heat, or performance

## Level 2: Simulate the Linux guest, built in this repo

Run the Alpine Xfce guest simulation:

```bash
docker compose -f guest-simulation/docker-compose.yml up --build
# Open http://127.0.0.1:6080/vnc.html
```

See [Alpine Xfce guest simulation](alpine-xfce-guest-simulation.md) and [guest-simulation README](../guest-simulation/README.md).

This simulates the guest desktop and container workflow, but not Android, Podroid, phone thermals, or USB passthrough. VNC has no password in this local simulation, so compose binds ports to `127.0.0.1` only.

Good for:
- Xfce recipes
- Docker and Podman recipes
- WordPress and SEO tool recipes
- Screenshots of the Linux side

## Level 3: Simulate Wi-Fi radios with mac80211_hwsim, guide built in this repo

See [mac80211_hwsim virtual radio guide](mac80211-hwsim-virtual-radio.md), the configs in `examples/hwsim/`, and the safe helper:

```bash
sh scripts/hwsim-lab.sh check
sh scripts/hwsim-lab.sh plan
```

On a suitable Linux host, `mac80211_hwsim` can simulate IEEE 802.11 radios in software. With hostapd and wpa_supplicant, one virtual radio can act as an access point and another as a station. A monitor interface can observe frames in the simulated radio space.

Good for:
- Learning 802.11 association and WPA2/WPA3 behaviour
- Testing hostapd and wpa_supplicant configs
- Capturing simulated frames for education

Limits:
- Needs a Linux kernel with the module available and permission to load it.
- It simulates the protocol stack, not real radio range, noise, antennas, or adapter firmware.
- It is not available in every cloud VM or container.

## Level 4: Android Emulator

Podroid ships an ARM64 ABI only. On an x86_64 PC, an ARM Android system image cannot use normal VM acceleration and will be very slow. Podroid would then run QEMU inside an emulated Android system, which is nested emulation. USB Wi-Fi adapter passthrough also would not prove the real phone workflow.

Use the Android Emulator only for a possible UI smoke test on a suitable ARM host. Do not use it as proof for the compatibility matrix.

## Level 5: Physical phone, still the gold standard

A real ARM64 Android phone is still needed for:
- Upstream Podroid device reports
- USB adapter compatibility reports
- Monitor mode proof on your own lab router
- Battery, heat, and performance notes
- Credible LinkedIn and blog results

## Recommended path for Haseem

1. Use the simulator now for GitHub, content, and report samples.
2. Add GitHub Actions so every push runs tests and generates a simulated report.
3. Test Podroid on a real phone when available and replace simulated rows with real device reports.
4. Ask Nouman for his phone model, adapter chipset, and Podroid version, with permission to credit or collaborate.
