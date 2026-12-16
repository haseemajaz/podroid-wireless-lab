# mac80211_hwsim Virtual Radio Guide

`mac80211_hwsim` is a Linux kernel module that simulates IEEE 802.11 radios in software. It lets one virtual radio act as an access point, another as a station, and another as a monitor, without real Wi-Fi hardware.

This is a protocol simulation. It does not simulate radio range, noise, antennas, adapter firmware, USB passthrough, or a physical Android phone.

## Safety and scope

- Use only the virtual radios created by `mac80211_hwsim`.
- Do not point these tools at a university, college, employer, neighbour, cafe, or client network.
- The example SSIDs and passphrase in this repo are lab-only. Change the passphrase before any shared demo.
- Run this on a Linux VM or spare Linux machine where you are allowed to load kernel modules.

## Requirements

- Linux host or VM with `mac80211_hwsim` available
- Root or sudo for `modprobe`, interface changes, hostapd, and wpa_supplicant
- `iw`, `ip`, `hostapd`, `wpa_supplicant`
- Optional: `tcpdump`, `tshark`, or Wireshark for simulated frame capture
- Optional: `airodump-ng` if you want to compare scan output, using only the virtual monitor interface

Check first:

```bash
sh scripts/hwsim-lab.sh check
sh scripts/hwsim-lab.sh plan
```

The check command only reports what is available. It does not load modules or change interfaces.

## Lab layout

| Virtual radio | Role | Example interface |
| --- | --- | --- |
| Radio 0 | Access point | `wlan0` |
| Radio 1 | Station or client | `wlan1` |
| Radio 2 | Monitor | `wlan2` or `mon0` |

Interface names can differ. Always confirm with `iw dev` after loading the module.

## Manual workflow

Load three virtual radios:

```bash
sudo modprobe mac80211_hwsim radios=3
iw dev
```

Start the WPA2 lab access point on the first radio. Edit the interface name in the config first if your system names it differently.

```bash
sudo hostapd examples/hwsim/hostapd-wpa2.conf
```

In a second terminal, connect the simulated station:

```bash
sudo wpa_supplicant -Dnl80211 -iwlan1 -c examples/hwsim/wpa_supplicant-lab.conf
```

In a third terminal, create a monitor interface on the third radio. Replace `phy2` with the phy shown by `iw dev` for the third radio.

```bash
sudo ip link set wlan2 down
sudo iw phy phy2 interface add mon0 type monitor
sudo ip link set mon0 up
sudo iw dev mon0 set channel 6
```

Capture simulated frames only:

```bash
sudo tcpdump -i mon0 -w simulated-hwsim.pcap
```

Stop hostapd and wpa_supplicant with Ctrl+C. Remove the monitor interface and unload the module when finished:

```bash
sudo ip link set mon0 down
sudo iw dev mon0 del
sudo modprobe -r mac80211_hwsim
```

## Open guest scenario

For a defensive comparison, stop the WPA2 access point and run the open guest config instead:

```bash
sudo hostapd examples/hwsim/hostapd-open-guest.conf
```

Then generate a simulated report with the repo simulator and compare the findings with the WPA2 scenario:

```bash
python3 simulator.py --scenario cafe-guest --out-dir simulated-output
python3 simulator.py --scenario clean-lab --out-dir simulated-output
```

## Troubleshooting

- `modprobe: FATAL: Module mac80211_hwsim not found`: the host kernel does not provide the module, or you are inside a container without host kernel access. Use a Linux VM with a full kernel.
- `Operation not permitted`: loading modules and changing wireless interfaces needs root on the host or VM.
- Interface names are not `wlan0`, `wlan1`, `wlan2`: use `iw dev` and edit the configs.
- NetworkManager keeps taking over interfaces: mark the virtual interfaces unmanaged or stop NetworkManager in the lab VM.
- No frames in capture: confirm the access point, station, and monitor are on the same channel. The examples use channel 6.
- Association fails: confirm the SSID and passphrase match in hostapd and wpa_supplicant configs.

## What to record for GitHub

- Linux distribution and kernel version
- Whether `mac80211_hwsim` loaded cleanly
- Interface names created
- hostapd and wpa_supplicant versions
- Whether association succeeded
- Whether monitor capture saw simulated frames
- Screenshots labelled virtual radio simulation

Do not claim this proves a USB adapter, Podroid, or a physical phone.
