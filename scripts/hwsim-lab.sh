#!/bin/sh
set -eu

# Safe helper for the mac80211_hwsim virtual radio lab.
# Default commands are read-only. Commands that load modules or change
# interfaces require HWSIM_LAB_CONFIRM=own-lab and sudo on your own VM.

cmd="${1:-plan}"

check_tool() {
  if command -v "$1" >/dev/null 2>&1; then
    printf 'found: %s (%s)\n' "$1" "$(command -v "$1")"
  else
    printf 'missing: %s\n' "$1"
  fi
}

require_confirm() {
  if [ "${HWSIM_LAB_CONFIRM:-}" != "own-lab" ]; then
    echo "Refusing to change the system."
    echo "Set HWSIM_LAB_CONFIRM=own-lab only on your own Linux VM or spare machine."
    exit 2
  fi
}

case "$cmd" in
  check)
    echo "mac80211_hwsim lab check, read-only"
    uname -a || true
    check_tool modprobe
    check_tool iw
    check_tool ip
    check_tool hostapd
    check_tool wpa_supplicant
    check_tool tcpdump
    if command -v modinfo >/dev/null 2>&1; then
      if modinfo mac80211_hwsim >/dev/null 2>&1; then
        echo "found: mac80211_hwsim kernel module"
      else
        echo "missing: mac80211_hwsim kernel module"
      fi
    else
      echo "missing: modinfo, cannot check kernel module"
    fi
    if command -v iw >/dev/null 2>&1; then
      echo
      echo "Current wireless interfaces:"
      iw dev || true
    fi
    ;;
  plan)
    cat <<'EOF'
mac80211_hwsim virtual radio plan

1. Run sh scripts/hwsim-lab.sh check
2. On your own Linux VM, load three virtual radios:
   HWSIM_LAB_CONFIRM=own-lab sh scripts/hwsim-lab.sh load
3. Confirm interface names with: iw dev
4. Start the lab access point in one terminal:
   sudo hostapd examples/hwsim/hostapd-wpa2.conf
5. Connect the simulated station in a second terminal:
   sudo wpa_supplicant -Dnl80211 -iwlan1 -c examples/hwsim/wpa_supplicant-lab.conf
6. Add a monitor interface on the third radio and capture simulated frames.
7. Stop hostapd and wpa_supplicant, then unload:
   HWSIM_LAB_CONFIRM=own-lab sh scripts/hwsim-lab.sh unload

This simulates the Wi-Fi protocol stack only. It does not prove a real
adapter, Podroid, USB passthrough, or a physical phone.
EOF
    ;;
  load)
    require_confirm
    echo "Loading mac80211_hwsim with 3 virtual radios"
    sudo modprobe mac80211_hwsim radios=3
    iw dev
    ;;
  unload)
    require_confirm
    echo "Unloading mac80211_hwsim"
    sudo modprobe -r mac80211_hwsim
    ;;
  *)
    echo "Usage: $0 [check|plan|load|unload]" >&2
    exit 1
    ;;
esac
