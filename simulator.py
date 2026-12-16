#!/usr/bin/env python3
"""Simulate a Podroid wireless lab without a physical phone.

This creates deterministic, clearly labelled simulated data:
- an airodump-ng style CSV scan
- a defensive Markdown report using wifi_audit.py
- a JSON timeline of simulated Podroid, Alpine, Xfce and USB adapter steps
- a standalone HTML dashboard with a phone frame and terminal view

It does not run Android, Podroid, a real radio, or any wireless attack.
Use it for demos, tests, screenshots, teaching, and GitHub CI when no
physical ARM64 phone or USB Wi-Fi adapter is available.
"""

from __future__ import annotations

import argparse
import html
import json
import random
import sys
from dataclasses import dataclass
from pathlib import Path

from wifi_audit import parse_airodump_csv, render_markdown


@dataclass(frozen=True)
class SimulatedAp:
    essid: str
    channel: int
    privacy: str
    cipher: str
    authentication: str
    power: int
    speed: int = 130


SCENARIOS: dict[str, list[SimulatedAp]] = {
    "small-office": [
        SimulatedAp("Tetra-Office", 6, "WPA2", "CCMP", "PSK", -44),
        SimulatedAp("Tetra-Guest", 6, "OPN", "", "", -58, 54),
        SimulatedAp("Tetra-Printer", 11, "WPA2", "CCMP", "PSK", -67),
        SimulatedAp("Old-Router", 11, "WPA", "TKIP", "PSK", -74, 54),
    ],
    "cafe-guest": [
        SimulatedAp("Cafe-Guest", 1, "OPN", "", "", -49, 54),
        SimulatedAp("Cafe-Staff", 6, "WPA2", "CCMP", "PSK", -52),
        SimulatedAp("Cafe-POS", 6, "WPA2", "CCMP", "PSK", -63),
    ],
    "clean-lab": [
        SimulatedAp("Tetra-Lab-WPA3", 6, "WPA3", "CCMP", "SAE", -41),
        SimulatedAp("Tetra-Lab-Guest", 11, "WPA2", "CCMP", "PSK", -55),
    ],
    "legacy-router": [
        SimulatedAp("Legacy-Home", 6, "WEP", "WEP", "", -60, 54),
        SimulatedAp("Legacy-Extender", 6, "WPA", "TKIP", "PSK", -71, 54),
        SimulatedAp("", 11, "WPA2", "CCMP", "PSK", -69),
    ],
}


def _mac(index: int, kind: int) -> str:
    return f"02:00:00:{kind:02x}:00:{index:02x}"


def build_scan_csv(scenario: str, seed: int = 7) -> str:
    if scenario not in SCENARIOS:
        raise ValueError(f"unknown scenario: {scenario}")
    rng = random.Random(seed)
    aps = SCENARIOS[scenario]
    lines = [
        "BSSID, First time seen, Last time seen, channel, Speed, Privacy, Cipher, Authentication, Power, # beacons, # IV, LAN IP, ID-length, ESSID, Key"
    ]
    for index, ap in enumerate(aps, start=1):
        power = ap.power + rng.randint(-3, 3)
        lines.append(
            f"{_mac(index, 1)}, 2026-12-17 03:50:00, 2026-12-17 03:50:20, {ap.channel}, {ap.speed}, "
            f"{ap.privacy}, {ap.cipher}, {ap.authentication}, {power}, {18 + index}, 0, 0.0.0.0, {len(ap.essid)}, {ap.essid},"
        )
    lines.extend(
        [
            "",
            "Station MAC, First time seen, Last time seen, Power, # packets, BSSID, Probed ESSIDs",
        ]
    )
    for index, ap in enumerate(aps[:3], start=1):
        lines.append(
            f"{_mac(index, 2)}, 2026-12-17 03:50:01, 2026-12-17 03:50:19, {-45 - index * 6}, {20 + index * 7}, {_mac(index, 1)}, {ap.essid}"
        )
    lines.append(
        f"{_mac(9, 2)}, 2026-12-17 03:50:02, 2026-12-17 03:50:18, -72, 4, (not associated),"
    )
    return "\n".join(lines) + "\n"


def build_timeline(scenario: str) -> list[dict[str, str]]:
    return [
        {"step": "1", "layer": "Android phone", "event": "SIMULATED: ARM64 phone, Android 14, no root"},
        {"step": "2", "layer": "Podroid", "event": "SIMULATED: QEMU backend selected because USB passthrough needs QEMU"},
        {"step": "3", "layer": "Alpine Linux", "event": "SIMULATED: Alpine VM boots, terminal ready, SSH on port 9922"},
        {"step": "4", "layer": "Xfce", "event": "SIMULATED: Xfce desktop opens through X11/VNC viewer"},
        {"step": "5", "layer": "USB adapter", "event": "SIMULATED: USB Wi-Fi adapter passed through, firmware package loaded"},
        {"step": "6", "layer": "Wireless scan", "event": f"SIMULATED: scan scenario '{scenario}' generated from synthetic lab data"},
        {"step": "7", "layer": "Report", "event": "Defensive report generated with MAC addresses redacted"},
    ]


def render_dashboard(scenario: str, scan_csv: str, report_md: str) -> str:
    aps, stations = parse_airodump_csv(scan_csv)
    rows = "\n".join(
        "<tr>"
        f"<td>{html.escape(ap.essid)}</td><td>{ap.channel}</td><td>{html.escape(ap.privacy or 'unknown')}</td>"
        f"<td>{html.escape(ap.cipher or 'unknown')}</td><td>{ap.power}</td>"
        "</tr>"
        for ap in aps
    )
    timeline = "\n".join(
        f"<li><strong>{html.escape(item['layer'])}</strong>: {html.escape(item['event'])}</li>"
        for item in build_timeline(scenario)
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulated Podroid Wireless Lab: {html.escape(scenario)}</title>
<style>
body {{ font-family: system-ui, sans-serif; margin: 0; background: #0f172a; color: #e2e8f0; }}
main {{ max-width: 1100px; margin: 0 auto; padding: 24px; }}
.badge {{ display: inline-block; background: #f59e0b; color: #111827; padding: 4px 10px; border-radius: 999px; font-weight: 700; }}
.grid {{ display: grid; grid-template-columns: 340px 1fr; gap: 24px; align-items: start; }}
.phone {{ background: #020617; border: 10px solid #334155; border-radius: 36px; padding: 18px; min-height: 560px; }}
.terminal {{ background: #000; color: #86efac; padding: 14px; border-radius: 14px; font-family: ui-monospace, monospace; white-space: pre-wrap; }}
.card {{ background: #1e293b; border-radius: 18px; padding: 18px; margin-bottom: 18px; }}
table {{ width: 100%; border-collapse: collapse; }} th, td {{ text-align: left; padding: 8px; border-bottom: 1px solid #334155; }}
pre {{ white-space: pre-wrap; background: #020617; padding: 14px; border-radius: 14px; overflow: auto; }}
@media (max-width: 800px) {{ .grid {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>
<main>
<p class="badge">SIMULATED, NO PHYSICAL DEVICE</p>
<h1>Podroid Wireless Lab Simulator</h1>
<p>Scenario: <strong>{html.escape(scenario)}</strong>. Synthetic data only. This does not prove Podroid, Android, USB passthrough, or monitor mode on real hardware.</p>
<div class="grid">
<section class="phone">
<h2>Simulated phone</h2>
<p>Nouman style setup, recreated safely:</p>
<div class="terminal">Podroid: QEMU backend
Alpine Linux: ready
Xfce: X11/VNC viewer
USB adapter: simulated
Monitor scan: synthetic
Stations seen: {len(stations)}</div>
<p>Use this screen for demos and teaching. Label every screenshot as simulated.</p>
</section>
<section>
<div class="card"><h2>Timeline</h2><ol>{timeline}</ol></div>
<div class="card"><h2>Simulated access points</h2><table><thead><tr><th>SSID</th><th>Channel</th><th>Privacy</th><th>Cipher</th><th>Power</th></tr></thead><tbody>{rows}</tbody></table></div>
<div class="card"><h2>Defensive report</h2><pre>{html.escape(report_md)}</pre></div>
</section>
</div>
</main>
</body>
</html>
"""


def write_simulation(scenario: str, out_dir: Path, seed: int = 7) -> dict[str, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    scan_csv = build_scan_csv(scenario, seed=seed)
    aps, stations = parse_airodump_csv(scan_csv)
    report_md = render_markdown(aps, stations, f"simulated-{scenario}.csv")
    files = {
        "scan_csv": out_dir / f"simulated-{scenario}.csv",
        "report_md": out_dir / f"simulated-{scenario}-report.md",
        "timeline_json": out_dir / f"simulated-{scenario}-timeline.json",
        "dashboard_html": out_dir / f"simulated-{scenario}-dashboard.html",
    }
    files["scan_csv"].write_text(scan_csv, encoding="utf-8")
    files["report_md"].write_text(report_md + "\n", encoding="utf-8")
    files["timeline_json"].write_text(
        json.dumps({"simulated": True, "scenario": scenario, "timeline": build_timeline(scenario)}, indent=2) + "\n",
        encoding="utf-8",
    )
    files["dashboard_html"].write_text(render_dashboard(scenario, scan_csv, report_md), encoding="utf-8")
    return files


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Simulate a Podroid wireless lab without a physical phone.")
    parser.add_argument("--scenario", choices=sorted(SCENARIOS), default="small-office")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--out-dir", default="simulated-output")
    parser.add_argument("--list", action="store_true", help="List scenarios and exit")
    args = parser.parse_args(argv)

    if args.list:
        print("\n".join(sorted(SCENARIOS)))
        return 0

    files = write_simulation(args.scenario, Path(args.out_dir), seed=args.seed)
    for name, path in files.items():
        print(f"{name}: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
