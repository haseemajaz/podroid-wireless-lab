# Alpine Xfce Guest Simulation

The guest simulation recreates the Alpine Linux and Xfce part of the Podroid screenshots on a PC with Docker or Podman.

Start here: [guest-simulation README](../guest-simulation/README.md)

## What it proves

- Alpine packages for Xfce, Xvfb, x11vnc, noVNC, and websockify can be assembled into a repeatable image.
- The wireless lab Python tools run inside an Alpine guest.
- Contributors can capture desktop screenshots and test recipes without a phone.

## What it does not prove

- Podroid booting on Android
- QEMU, AVF, or UML backend behaviour on a phone
- USB Wi-Fi adapter passthrough
- Monitor mode or packet injection
- Phone battery, heat, or performance

## Recommended recipes to test in the guest

1. Python SEO crawler recipe
2. WordPress container recipe, if Docker or Podman is added in a later layer
3. Xfce terminal workflow for the wireless simulator
4. Report generation and dashboard screenshot workflow
