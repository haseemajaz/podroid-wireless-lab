# Podroid USB Wi-Fi Lab Setup

This guide is for an authorized lab: your own phone, your own USB adapter, and your own spare router or access point.

## What you need

- ARM64 Android phone, Android 8 or newer
- Podroid installed from the official GitHub release
- USB-C OTG adapter or powered USB hub
- USB Wi-Fi adapter with a Linux supported chipset
- Spare router or access point that you own, reset for lab use
- A test SSID that does not expose your home or office network

## Key facts

- Podroid USB passthrough is available on the QEMU backend.
- Enable USB passthrough in Settings while the VM is stopped, because it adds a USB controller at boot.
- Android will ask for permission when the USB device is attached.
- The guest image ships without Wi-Fi firmware, so install the firmware package for your chipset inside Alpine, then replug the adapter.
- Examples from Podroid documentation: `linux-firmware-rtw88` for RTL8821AU, RTL8812AU and RTL8814AU dongles, and `linux-firmware-rtlwifi` for RTL8188 and RTL8192 dongles.

## Lab workflow

1. Set up the spare router with a test SSID, for example `Tetra-Lab`.
2. Start with safe settings, then change one setting at a time for learning: open guest network, WPA2-AES, WPA3-SAE, WPS on or off, guest isolation on or off.
3. In Podroid, confirm the USB adapter appears inside Alpine Linux.
4. Confirm the Linux driver and firmware loaded without errors.
5. Run a short scan of your lab SSID only and save the CSV output.
6. Generate a defensive report:

```bash
python3 wifi_audit.py your-lab-scan.csv -o report.md
```

7. Fix one finding at a time and rescan your lab router to prove the fix.

## What to record for each test

- Phone model and Android version
- Podroid version and backend
- USB adapter model, chipset, and hardware revision
- Firmware package installed in Alpine
- Router model and firmware version
- Lab SSID settings tested
- What worked, what failed, and the exact error text
- Battery drain and heat during the test

Do not post real passwords, full MAC addresses, client names, or scans of networks you do not own.
