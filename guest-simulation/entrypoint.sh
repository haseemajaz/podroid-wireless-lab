#!/bin/sh
set -eu

# Local simulation only. VNC has no password, so compose binds ports to
# 127.0.0.1 on the host. Do not expose this container to a public network.
mkdir -p "$HOME/.config" /tmp/.X11-unix
rm -f /tmp/.X0-lock

echo "SIMULATED GUEST: Alpine Linux plus Xfce, no Android, no physical phone"
echo "Starting Xvfb on $DISPLAY at $RESOLUTION"
Xvfb "$DISPLAY" -screen 0 "$RESOLUTION" -ac +extension GLX +render -noreset &
XVFB_PID=$!

sleep 2
echo "Starting Xfce"
dbus-launch --exit-with-session startxfce4 &
XFCE_PID=$!

sleep 3
echo "Starting x11vnc on 127.0.0.1:$VNC_PORT"
x11vnc -display "$DISPLAY" -forever -shared -nopw -listen 127.0.0.1 -rfbport "$VNC_PORT" -bg -o /tmp/x11vnc.log

echo "Starting noVNC on port $NOVNC_PORT"
echo "Open http://127.0.0.1:$NOVNC_PORT/vnc.html on the host"
websockify --web=/usr/share/novnc "$NOVNC_PORT" "127.0.0.1:$VNC_PORT" &
WEBSOCKIFY_PID=$!

trap 'kill "$WEBSOCKIFY_PID" "$XFCE_PID" "$XVFB_PID" 2>/dev/null || true' INT TERM
wait "$WEBSOCKIFY_PID"
