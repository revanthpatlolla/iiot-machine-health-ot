# Industrial Machine Health Monitoring System (OT)

A small but complete Operational Technology (OT) / Industrial Control System (ICS)
setup: a vibration sensor on a Raspberry Pi publishes machine-health data over
Modbus TCP, and a SCADA-style dashboard reads it live over the network and raises alarms.

Built as the foundation for an OT security project. Part 2 attacks and defends this link.

## Architecture

    GY-521 / MPU6050            Raspberry Pi 3
    (vibration sensor)  --I2C-->  calibrate + RMS + alarm
                                        |
                                  Modbus TCP server (port 502)
                                        |  network
                        +---------------+---------------+
                        |                               |
                SCADA web dashboard            Modbus client (Kali)

## Hardware

| Part | Detail |
| --- | --- |
| Raspberry Pi 3 Model B | Runs the sensor logic and the Modbus server |
| GY-521 (MPU6050) | 3-axis accelerometer + gyroscope, over I2C |
| Wiring | VCC to 3.3V (pin 1), GND (pin 6), SDA to GPIO2 (pin 3), SCL to GPIO3 (pin 5) |

## How it works

1. Read the sensor over I2C (Inter-Integrated Circuit) at address 0x68.
2. Calibrate by averaging 500 still readings to remove each axis's offset.
3. Measure vibration as the RMS (Root Mean Square) of the acceleration: one number
   plus a status of NORMAL, WARNING or ALARM.
4. Publish over Modbus TCP as holding registers.
5. Monitor from a web dashboard, or any Modbus client, over the network.

## Modbus register map

| Register | Value | Scaling |
| --- | --- | --- |
| 0 | Vibration RMS | x 10000 |
| 1 | Status | 0 normal, 1 warning, 2 alarm |
| 2 | Temperature (C) | x 10 |
| 3 | Alarm threshold | x 10000 |

## Files

| File | Purpose |
| --- | --- |
| firmware/read_vibration.py | Read raw accel, gyro, temperature |
| firmware/calibrate.py | Measure and save sensor offsets |
| firmware/vibration_monitor.py | Calibrated RMS vibration with alarm status |
| scada/modbus_client.py | Read the registers over the network |
| scada/dashboard.py | SCADA web dashboard (open http://PI-IP:8000) |

## Run

On the Pi: sudo python3 modbus_server.py and python3 dashboard.py.
Then open http://PI-IP:8000 in a browser.

## Security (Part 2)

Modbus TCP has no authentication and no encryption. Part 2 reads and writes the registers
from an attacker machine (disabling the alarm by overwriting register 3), then defends with
network segmentation and anomaly detection, following ISA/IEC 62443.

## Acknowledgements

- Designed, wired and operated by Revanth Patlolla (B.Tech EIE, VNR VJIET).
- Built with step-by-step guidance from Claude (Anthropic), used as a learning and
  pair-programming assistant.
- Notes and messages dictated with Wispr Flow.

## Security: Attack & Defense (OT/ICS)

Beyond monitoring, this project includes a full **attack-and-defense** exercise on the live hardware, treating the Modbus layer as an industrial control system (ICS).

- **Attack** (`attack/`) — nmap reconnaissance, a Modbus register-overwrite exploit that disables the vibration alarm, and a Wireshark capture proving Modbus traffic is unauthenticated plaintext.
- **Defense** (`defense/`) — two independent layers:
  - **Detection** — a watchdog service that monitors register integrity and logs tampering.
  - **Segmentation** — a host firewall (ufw) that hides the Modbus port from the network.
  - The server and watchdog run as **systemd services** (auto-start on boot, auto-restart on crash); the whole defense survives a power cycle.

See `defense/README.md` for the full write-up, commands, and evidence. Mapped to **IEC 62443** concepts: zones & conduits, least privilege, defense in depth, integrity monitoring.
