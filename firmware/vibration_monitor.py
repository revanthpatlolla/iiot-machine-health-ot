#!/usr/bin/env python3
"""Calibrated vibration monitor for the MPU6050: RMS vibration + status."""
import json
import math
import time
from smbus2 import SMBus

MPU_ADDR = 0x68
PWR_MGMT_1 = 0x6B
DATA_START = 0x3B
OFFSETS_FILE = "/home/suhaspatlolla/mpu_offsets.json"
WINDOW = 100                 # readings per measurement (about 0.5 s)
WARNING_G = 0.02             # starting thresholds, to be tuned on the real motor
ALARM_G = 0.10


def to_signed(high, low):
    value = (high << 8) | low
    return value - 0x10000 if value >= 0x8000 else value


def read_all(bus, off):
    """Read accel (g) and gyro (deg/s) with calibration offsets removed."""
    d = bus.read_i2c_block_data(MPU_ADDR, DATA_START, 14)
    ax = to_signed(d[0], d[1]) / 16384.0 - off["ax"]
    ay = to_signed(d[2], d[3]) / 16384.0 - off["ay"]
    az = to_signed(d[4], d[5]) / 16384.0 - off["az"]
    gx = to_signed(d[8], d[9]) / 131.0 - off["gx"]
    gy = to_signed(d[10], d[11]) / 131.0 - off["gy"]
    gz = to_signed(d[12], d[13]) / 131.0 - off["gz"]
    temp = to_signed(d[6], d[7]) / 340.0 + 36.53
    return ax, ay, az, gx, gy, gz, temp


def vibration_rms(magnitudes):
    """RMS of the shaking around the average (removes gravity and tilt)."""
    mean = sum(magnitudes) / len(magnitudes)
    return math.sqrt(sum((m - mean) ** 2 for m in magnitudes) / len(magnitudes))


def status(rms):
    if rms >= ALARM_G:
        return "ALARM"
    if rms >= WARNING_G:
        return "WARNING"
    return "NORMAL"


def main():
    with open(OFFSETS_FILE) as f:
        off = json.load(f)
    bus = SMBus(1)
    bus.write_byte_data(MPU_ADDR, PWR_MGMT_1, 0)
    time.sleep(0.1)
    print("Vibration monitor running... press Ctrl+C to stop")
    try:
        while True:
            mags = []
            for _ in range(WINDOW):
                ax, ay, az, gx, gy, gz, temp = read_all(bus, off)
                mags.append(math.sqrt(ax * ax + ay * ay + az * az))
                time.sleep(0.005)
            rms = vibration_rms(mags)
            print(f"Vibration RMS {rms:.4f} g  [{status(rms):7}]  "
                  f"Gyro X={gx:+6.1f} Y={gy:+6.1f} Z={gz:+6.1f} deg/s  "
                  f"Temp {temp:.1f} C")
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        bus.close()


if __name__ == "__main__":
    main()
