# Podroid Wireless Lab

A defensive Wi-Fi audit toolkit and lab notebook for running Linux on a non-rooted Android phone with [Podroid](https://github.com/ExTV/Podroid), then assessing only networks you own or have written permission to test.

The first tool in this repo reads an `airodump-ng` CSV scan you already collected and turns it into a clean Markdown report with basic findings and fixes. It does not capture traffic, join networks, guess passwords, or send wireless frames. MAC addresses are redacted by default.

## Why this exists

Podroid can boot Alpine Linux on Android without root, run containers, show an Xfce desktop through X11/VNC, and pass a USB device into the VM on the QEMU backend. That makes a spare phone useful as a portable Linux lab.

The hard part for beginners is not running a scan. The hard part is knowing what the scan means, what it does not prove, and how to fix the network. This repo focuses on that defensive side.

## Quick start

```bash
python3 wifi_audit.py examples/lab-scan-01.csv -o report.md
python3 wifi_audit.py examples/lab-scan-01.csv --json
python3 simulator.py --scenario small-office --out-dir simulated-output
python3 -m unittest discover -s tests
```

No physical phone yet? The simulator creates a clearly labelled simulated scan, report, timeline, and HTML dashboard for demos, teaching, screenshots, and GitHub CI. It does not prove Podroid, USB passthrough, or monitor mode on real hardware.

Simulate the Alpine Xfce guest on a PC:

```bash
docker compose -f guest-simulation/docker-compose.yml up --build
# Open http://127.0.0.1:6080/vnc.html
```

Simulate Wi-Fi radios on a suitable Linux VM:

```bash
sh scripts/hwsim-lab.sh check
sh scripts/hwsim-lab.sh plan
```

Example output is generated from synthetic lab data in `examples/lab-scan-01.csv`. No real network data is included.

## What the report checks

- Open networks
- WEP and WPA1-era security
- TKIP cipher use
- Pre-shared key reminders
- Hidden SSIDs
- Repeated channels in the scan
- Manual checks a scan cannot prove, including WPS, firmware, admin access, and guest isolation

## Lab guides

- [Simulation without a physical phone](docs/simulation.md)
- [Alpine Xfce guest simulation](docs/alpine-xfce-guest-simulation.md)
- [mac80211_hwsim virtual radio guide](docs/mac80211-hwsim-virtual-radio.md)
- [Podroid USB Wi-Fi lab setup](docs/podroid-usb-wifi-lab.md)
- [Adapter and device compatibility matrix](docs/compatibility-matrix.md)
- [Authorized audit checklist](docs/audit-checklist.md)

## Safety and permission

Use this project only on equipment you own or have explicit written permission to assess. Do not test a university, college, employer, neighbour, cafe, or client network without permission from the owner. A scan screenshot is not permission.

## Roadmap

- Podroid device test reports from real phones
- USB Wi-Fi adapter compatibility reports with chipset and firmware package
- Xfce and container recipes for WordPress, SEO tools, and Python development on Podroid
- HTML report export
- Urdu setup guide
- Tetra Wi-Fi security check report template for small businesses

## Contributing

Device and adapter reports are welcome. Please use the issue templates and remove personal MAC addresses, passwords, exact home locations, and client names before posting.

## License

MIT
