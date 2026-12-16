# Wi-Fi Defensive Audit Report

Source scan: `lab-scan-01.csv`

Scope note: this report is for a network you own or have written permission to assess. MAC addresses are redacted by default.

## Summary

- Access points in scan: 3
- Open access points: 1
- Stations in scan: 2

## Channel notes

- Channel 6 has 2 access points in the scan. Check for co-channel overlap and prefer 1, 6, or 11 on 2.4 GHz.

## Access points

### Tetra-Lab-5G

- BSSID: `02:00:00:xx:xx:xx`
- Channel: 6
- Privacy: WPA2
- Cipher: CCMP
- Authentication: PSK
- Signal power: -42
- Findings:
  - Pre-shared key in use: confirm the passphrase is long, unique, and rotated when staff leave. Prefer WPA3-SAE where clients support it.

### Tetra-Lab-Guest

- BSSID: `02:00:00:xx:xx:xx`
- Channel: 6
- Privacy: OPN
- Cipher: unknown
- Authentication: unknown
- Signal power: -61
- Findings:
  - Open network: use WPA3 or WPA2-AES, or isolate it as a guest network with client isolation.

### Old-Lab-Router

- BSSID: `02:00:00:xx:xx:xx`
- Channel: 11
- Privacy: WPA
- Cipher: TKIP
- Authentication: PSK
- Signal power: -73
- Findings:
  - TKIP cipher found: use AES/CCMP or WPA3-SAE only.
  - WPA1-era security found: upgrade the access point settings or hardware.
  - Pre-shared key in use: confirm the passphrase is long, unique, and rotated when staff leave. Prefer WPA3-SAE where clients support it.

## Manual checks the scan cannot prove

- WPS is disabled on every access point.
- Router and access point firmware is current.
- Admin passwords are unique and remote management is off or restricted.
- Guest Wi-Fi cannot reach office computers, printers, cameras, or router admin pages.
- WPA3-SAE or WPA2-AES is used, with a long unique passphrase.
- Old staff and contractor access has been removed.

