#!/usr/bin/env python3
"""Calibrate the MPU6050: measure the sensor's offsets while it is still."""
import json
import time
from smbus2 import SMBus

MPU_ADDR = 0x68
PWR_MGMT_1 = 0x6B
DATA_START = 0x3B      # accel X high byte; 14 bytes of data start here
SAMPLES = 500
OFFSETS_FILE = "/home/suhaspatlolla/mpu_offsets.json"


def to_signed(high, low):
    value = (high << 8) | low
    return value - 0x10000 if value >= 0x8000 else value


def read_all(bus):
    """Read accel, temp and gyro in one go (14 bytes) and convert to units."""
    d = bus.read_i2c_block_data(MPU_ADDR, DATA_START, 14)
    ax, ay, az = (to_signed(d[i], d[i + 1]) / 16384.0 for i in (0, 2, 4))
    gx, gy, gz = (to_signed(d[i], d[i + 1]) / 131.0 for i in (8, 10, 12))
    return ax, ay, az, gx, gy, gz


def main():
    bus = SMBus(1)
    bus.write_byte_data(MPU_ADDR, PWR_MGMT_1, 0)   # wake the sensor
    time.sleep(0.1)

    print("Keep the sensor FLAT and STILL. Starting in 3 seconds...")
    time.sleep(3)

    totals = [0.0] * 6
    for i in range(SAMPLES):
        for k, value in enumerate(read_all(bus)):
            totals[k] += value
        time.sleep(0.005)
        if i % 100 == 0:
            print(f"  sample {i}/{SAMPLES}")
    bus.close()

    ax, ay, az, gx, gy, gz = (t / SAMPLES for t in totals)
    offsets = {
        "ax": ax, "ay": ay, "az": az - 1.0,   # flat: Z should read +1 g (gravity)
        "gx": gx, "gy": gy, "gz": gz,         # still: gyro should read 0
    }
    with open(OFFSETS_FILE, "w") as f:
        json.dump(offsets, f, indent=2)

    print("\nOffsets saved to", OFFSETS_FILE)
    for name, value in offsets.items():
        print(f"  {name}: {value:+.4f}")


if __name__ == "__main__":
    main()
