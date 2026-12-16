# Alpine Xfce Guest Simulation

This simulates the Linux guest layer from the Podroid screenshots: Alpine Linux, Xfce desktop, terminal, and VNC-style access in a browser.

It does not simulate Android, Podroid itself, phone thermals, USB passthrough, a real Wi-Fi adapter, or monitor mode. Label screenshots from this container as simulated guest, not as a physical phone test.

## Run with Docker Compose

From the repository root:

```bash
docker compose -f guest-simulation/docker-compose.yml up --build
```

Then open:

```text
http://127.0.0.1:6080/vnc.html
```

Stop it with Ctrl+C, then:

```bash
docker compose -f guest-simulation/docker-compose.yml down
```

## Run with Podman

```bash
podman build -f guest-simulation/Dockerfile.alpine-xfce -t podroid-wireless-lab/alpine-xfce-guest:simulated .
podman run --rm -p 127.0.0.1:6080:6080 -p 127.0.0.1:5900:5900 podroid-wireless-lab/alpine-xfce-guest:simulated
```

## Check inside the guest

```bash
docker compose -f guest-simulation/docker-compose.yml exec alpine-xfce-guest check-guest.sh
```

Or run a one-off check without the desktop:

```bash
docker run --rm --entrypoint check-guest.sh podroid-wireless-lab/alpine-xfce-guest:simulated
```

## Safety

VNC in this simulation has no password for local convenience. Compose binds both ports to `127.0.0.1` only. Do not change the binding to `0.0.0.0`, do not port-forward it, and do not run it on a public server without adding authentication and TLS.

## What to capture for GitHub and content

- Xfce desktop in the browser, labelled simulated guest
- Terminal running `python3 simulator.py --scenario small-office`
- Generated dashboard and report
- Notes on image size, startup time, RAM use, and what failed

## Next proof step

Replace this simulation with a real Podroid test on an ARM64 Android phone, then add a device report to the compatibility matrix.
