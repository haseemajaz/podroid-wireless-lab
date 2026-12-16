# Compatibility Matrix

Community test reports for Podroid phones and USB Wi-Fi adapters. Add a row only after a real test. Mark unknown fields as `unknown`, do not guess.

| Phone | Android | Podroid version | Backend | USB adapter | Chipset | Firmware package | Monitor mode in lab | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Example only | 14 | unknown | QEMU | Example dongle | RTL8812AU | linux-firmware-rtw88 | Not tested yet | Replace this row with a real report |

## How to submit a report

Open an issue with the device report or adapter report template. Include:

- Exact phone model and Android version
- Podroid version and backend
- Adapter model, chipset, and hardware revision if known
- Firmware package installed inside Alpine
- Whether the adapter appeared in Linux
- Whether monitor mode worked on your own lab router
- Error messages, with passwords and full MAC addresses removed
