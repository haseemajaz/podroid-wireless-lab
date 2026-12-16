#!/usr/bin/env python3
"""Turn an authorized airodump-ng CSV scan into a defensive Wi-Fi report.

This tool only reads a scan file you already collected from a network you own
or have written permission to assess. It does not capture traffic, join a
network, guess passwords, or send any wireless frames.

MAC addresses are redacted by default so reports can be shared safely.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class AccessPoint:
    bssid: str
    channel: int | None
    privacy: str
    cipher: str
    authentication: str
    power: int | None
    essid: str
    findings: list[str]


@dataclass
class Station:
    mac: str
    power: int | None
    packets: int | None
    bssid: str
    probed_essids: str


def _clean_row(row: dict) -> dict:
    return {(key or "").strip(): value for key, value in row.items()}


def _int_or_none(value: str) -> int | None:
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


def redact_mac(mac: str) -> str:
    parts = [part for part in mac.strip().split(":") if part]
    if len(parts) != 6:
        return "redacted"
    return ":".join(parts[:3] + ["xx", "xx", "xx"])


def findings_for_ap(privacy: str, cipher: str, authentication: str, essid: str) -> list[str]:
    privacy_u = privacy.upper()
    cipher_u = cipher.upper()
    auth_u = authentication.upper()
    findings: list[str] = []

    if "OPN" in privacy_u or privacy_u in {"", "OPEN"}:
        findings.append("Open network: use WPA3 or WPA2-AES, or isolate it as a guest network with client isolation.")
    if "WEP" in privacy_u:
        findings.append("WEP is obsolete: replace it with WPA3 or WPA2-AES.")
    if "TKIP" in cipher_u:
        findings.append("TKIP cipher found: use AES/CCMP or WPA3-SAE only.")
    if "WPA" in privacy_u and "WPA2" not in privacy_u and "WPA3" not in privacy_u:
        findings.append("WPA1-era security found: upgrade the access point settings or hardware.")
    if "PSK" in auth_u and "SAE" not in auth_u:
        findings.append("Pre-shared key in use: confirm the passphrase is long, unique, and rotated when staff leave. Prefer WPA3-SAE where clients support it.")
    if not essid.strip():
        findings.append("Hidden SSID: hiding the name is not a security control, and clients may probe for it elsewhere.")
    if not findings:
        findings.append("No basic encryption finding from the scan fields. Still verify WPS is off, firmware is current, and guest traffic is isolated.")
    return findings


def parse_airodump_csv(text: str, redact: bool = True) -> tuple[list[AccessPoint], list[Station]]:
    """Parse the two-section CSV format written by airodump-ng."""
    lines = text.splitlines()
    station_start = None
    for index, line in enumerate(lines):
        if line.strip().startswith("Station MAC"):
            station_start = index
            break

    ap_text = "\n".join(lines[:station_start] if station_start is not None else lines)
    station_text = "\n".join(lines[station_start:]) if station_start is not None else ""

    access_points: list[AccessPoint] = []
    for raw_row in csv.DictReader(io.StringIO(ap_text)):
        row = _clean_row(raw_row)
        if not row or not row.get("BSSID"):
            continue
        bssid = row["BSSID"].strip()
        if not bssid or bssid == "BSSID":
            continue
        essid = (row.get("ESSID") or "").strip()
        privacy = (row.get("Privacy") or "").strip()
        cipher = (row.get("Cipher") or "").strip()
        authentication = (row.get("Authentication") or "").strip()
        access_points.append(
            AccessPoint(
                bssid=redact_mac(bssid) if redact else bssid,
                channel=_int_or_none(row.get("channel") or row.get("Channel") or ""),
                privacy=privacy,
                cipher=cipher,
                authentication=authentication,
                power=_int_or_none(row.get("Power") or ""),
                essid=essid or "(hidden)",
                findings=findings_for_ap(privacy, cipher, authentication, essid),
            )
        )

    stations: list[Station] = []
    if station_text:
        for raw_row in csv.DictReader(io.StringIO(station_text)):
            row = _clean_row(raw_row)
            if not row or not row.get("Station MAC"):
                continue
            mac = row["Station MAC"].strip()
            bssid = (row.get("BSSID") or "").strip()
            stations.append(
                Station(
                    mac=redact_mac(mac) if redact else mac,
                    power=_int_or_none(row.get("Power") or ""),
                    packets=_int_or_none(row.get("# packets") or ""),
                    bssid=redact_mac(bssid) if redact and ":" in bssid else bssid,
                    probed_essids=(row.get("Probed ESSIDs") or "").strip(),
                )
            )
    return access_points, stations


def channel_notes(access_points: list[AccessPoint]) -> list[str]:
    counts = Counter(ap.channel for ap in access_points if ap.channel is not None)
    notes: list[str] = []
    for channel, count in sorted(counts.items()):
        if count > 1:
            notes.append(f"Channel {channel} has {count} access points in the scan. Check for co-channel overlap and prefer 1, 6, or 11 on 2.4 GHz.")
    if not notes:
        notes.append("No repeated channel was found in the scan.")
    return notes


def render_markdown(access_points: list[AccessPoint], stations: list[Station], source_name: str) -> str:
    open_count = sum(1 for ap in access_points if "OPN" in ap.privacy.upper())
    lines = [
        "# Wi-Fi Defensive Audit Report",
        "",
        f"Source scan: `{source_name}`",
        "",
        "Scope note: this report is for a network you own or have written permission to assess. MAC addresses are redacted by default.",
        "",
        "## Summary",
        "",
        f"- Access points in scan: {len(access_points)}",
        f"- Open access points: {open_count}",
        f"- Stations in scan: {len(stations)}",
        "",
        "## Channel notes",
        "",
    ]
    lines.extend(f"- {note}" for note in channel_notes(access_points))
    lines.extend(["", "## Access points", ""])
    for ap in access_points:
        lines.extend(
            [
                f"### {ap.essid}",
                "",
                f"- BSSID: `{ap.bssid}`",
                f"- Channel: {ap.channel if ap.channel is not None else 'unknown'}",
                f"- Privacy: {ap.privacy or 'unknown'}",
                f"- Cipher: {ap.cipher or 'unknown'}",
                f"- Authentication: {ap.authentication or 'unknown'}",
                f"- Signal power: {ap.power if ap.power is not None else 'unknown'}",
                "- Findings:",
            ]
        )
        lines.extend(f"  - {finding}" for finding in ap.findings)
        lines.append("")
    lines.extend(
        [
            "## Manual checks the scan cannot prove",
            "",
            "- WPS is disabled on every access point.",
            "- Router and access point firmware is current.",
            "- Admin passwords are unique and remote management is off or restricted.",
            "- Guest Wi-Fi cannot reach office computers, printers, cameras, or router admin pages.",
            "- WPA3-SAE or WPA2-AES is used, with a long unique passphrase.",
            "- Old staff and contractor access has been removed.",
            "",
        ]
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create a defensive Wi-Fi report from an authorized airodump-ng CSV scan.")
    parser.add_argument("csv_file", help="Path to the airodump-ng CSV file")
    parser.add_argument("-o", "--output", help="Markdown report path. Defaults to stdout.")
    parser.add_argument("--json", action="store_true", help="Print JSON instead of Markdown")
    parser.add_argument("--show-macs", action="store_true", help="Do not redact MAC addresses. Use only for private reports.")
    args = parser.parse_args(argv)

    path = Path(args.csv_file)
    if not path.is_file():
        parser.error(f"file not found: {path}")

    access_points, stations = parse_airodump_csv(
        path.read_text(encoding="utf-8", errors="replace"),
        redact=not args.show_macs,
    )

    if args.json:
        output = json.dumps(
            {
                "access_points": [asdict(ap) for ap in access_points],
                "stations": [asdict(station) for station in stations],
                "channel_notes": channel_notes(access_points),
            },
            indent=2,
        )
    else:
        output = render_markdown(access_points, stations, path.name)

    if args.output:
        Path(args.output).write_text(output + "\n", encoding="utf-8")
        print(f"Wrote {args.output}")
    else:
        print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
