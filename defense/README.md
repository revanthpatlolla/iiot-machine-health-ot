# Defense — OT Security Hardening

This folder documents the **defensive** half of the project: detecting and blocking the Modbus attack demonstrated in `../attack/`.

## The threat

The machine-health system exposes its data over **Modbus TCP (port 502)**, a protocol with **no authentication and no encryption**. Any device on the network can read or overwrite the holding registers. The attack in `../attack/disable_alarm.py` overwrites **register 3** (the alarm threshold) with `65535`, pushing the trip point to 6.5535 g so the alarm never fires — blinding the operator while the machine runs unsafe.

## Two layers of defense (defense in depth)

### Layer 1 — Detection (`anomaly_monitor.py`)

An integrity monitor that polls register 3 once per second and compares it to the only legitimate value (`1000` = 0.10 g × 10000). Any change triggers an `INTEGRITY ALERT` written to both the journal and a forensic log (`evidence/security_alerts.log`). It runs as a non-root user (least privilege).

### Layer 2 — Segmentation (firewall)

A host firewall (ufw) hides the Modbus port from the network while letting the local dashboard and watchdog (loopback) keep working. SSH stays open so the box remains manageable.

    sudo ufw allow 22/tcp      # keep SSH reachable
    sudo ufw deny 502/tcp      # block Modbus from the network
    sudo ufw enable
    sudo systemctl enable ufw  # survive reboots

Result: an external attacker sees `502/tcp filtered` (nmap) and gets `timed out` on connect, while loopback clients are unaffected.

## Always-on (systemd)

The Modbus server and the watchdog run as **systemd services**, so they start on boot and restart on crash — no human needed. Service files: `modbus-server.service`, `anomaly-monitor.service`.

    sudo cp *.service /etc/systemd/system/
    sudo systemctl daemon-reload
    sudo systemctl enable --now modbus-server.service
    sudo systemctl enable --now anomaly-monitor.service

Verified by power-cycling the Pi: server, watchdog, and firewall all return automatically, and the attack stays blocked.

## Evidence

- `evidence/security_alerts.log` — real integrity alerts caught by the watchdog, including a live catch while the firewall was briefly down (defense in depth, proven by accident).
- `evidence/attack_blocked.txt` — nmap showing `502/tcp filtered` and the attack timing out once the firewall was in place.

## Mapping to IEC 62443

- **Zones & conduits** — the firewall isolates the control service from the general network.
- **Least privilege** — the watchdog runs as an unprivileged user.
- **Defense in depth** — detection and segmentation
