#!/bin/sh
set -eu

echo "SIMULATED GUEST CHECK"
echo "OS:"
cat /etc/os-release
echo
echo "Kernel and architecture:"
uname -a
echo
echo "Desktop tools:"
command -v startxfce4
command -v Xvfb
command -v x11vnc
command -v websockify
echo
echo "Wireless lab tools:"
python3 --version
python3 simulator.py --list
python3 wifi_audit.py examples/lab-scan-01.csv | head -n 20
