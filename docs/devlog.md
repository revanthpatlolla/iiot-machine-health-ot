# Development Log

Industrial Machine Health Monitoring System (OT security project)

## 3 Dec 2026 - Day 1

- Set up GitHub profile and the iiot-machine-health-ot repo
- Installed Git on Kali Linux and set up SSH key login to GitHub
- Connected to a Raspberry Pi 3 over SSH and enabled I2C
- Wired the GY-521 (MPU6050): VCC to 3.3V, GND, SDA to GPIO2, SCL to GPIO3
- Detected the sensor at I2C address 0x68 using i2cdetect
- Wrote read_vibration.py: reads acceleration (g), rotation (deg/s) and temperature
- Found the gyro reads about -4, +2.5, +1.5 deg/s at rest, so calibration is needed

## 4 Dec 2026 - Day 2

- Switched the Pi to console mode to free memory (the Pi 3 has only 1 GB RAM)
- Wrote calibrate.py: averaged 500 still readings to measure sensor offsets, saved to JSON
- Wrote vibration_monitor.py: calibrated RMS vibration with NORMAL / WARNING / ALARM status
- Wrote modbus_server.py: the Pi serves the data as Modbus TCP holding registers on port 502
- Wrote modbus_client.py on Kali: reads those registers over the network
- Scanned the Pi with nmap and confirmed port 502 is open
- Wrote dashboard.py: a SCADA web dashboard with a live gauge and alarm status
- Full chain works: sensor to calibrate to RMS and alarm to Modbus TCP to SCADA dashboard
- Recorded a demo video of the alarm triggering when the sensor is shaken

##  6 Dec 2026 - Day 3

- Wrote attack/disable_alarm.py that makes the threshold of alarm high, so even heavy vibrations does not trigger alarm
- Now ran this code and managed to edit treshold via Modbus TCP as it is not authenticated 
- The code works and even if the sensor is subjected to high vibrations the alarm did not show up
- Restored the real treshold and the alarm works correctly again
