#!/usr/bin/env python3
"""Read vibration data from the MPU6050 (GY-521) over I2C."""
import time
from smbus2 import SMBus

I2C_BUS = 1          # I2C bus 1 = Pi pins 3 (SDA) and 5 (SCL)
MPU_ADDR = 0x68      # the address i2cdetect found
PWR_MGMT_1 = 0x6B    # power register: write 0 to wake the sensor
ACCEL_XOUT_H = 0x3B  # first accelerometer register
TEMP_OUT_H = 0x41    # temperature register
GYRO_XOUT_H = 0x43   # first gyroscope register


def read_word(bus, reg):
    """Read two bytes (high, low) and turn them into a signed number."""
    high = bus.read_byte_data(MPU_ADDR, reg)
    low = bus.read_byte_data(MPU_ADDR, reg + 1)
    value = (high << 8) | low
    if value >= 0x8000:
        value -= 0x10000
    return value


def main():
    bus = SMBus(I2C_BUS)
    bus.write_byte_data(MPU_ADDR, PWR_MGMT_1, 0)  # wake up the sensor
    time.sleep(0.1)
    print("Reading MPU6050... press Ctrl+C to stop")
    try:
        while True:
            ax = read_word(bus, ACCEL_XOUT_H) / 16384.0      # g
            ay = read_word(bus, ACCEL_XOUT_H + 2) / 16384.0
            az = read_word(bus, ACCEL_XOUT_H + 4) / 16384.0
            gx = read_word(bus, GYRO_XOUT_H) / 131.0         # degrees per second
            gy = read_word(bus, GYRO_XOUT_H + 2) / 131.0
            gz = read_word(bus, GYRO_XOUT_H + 4) / 131.0
            temp = read_word(bus, TEMP_OUT_H) / 340.0 + 36.53  # deg C
            print(f"Accel (g) X={ax:+.2f} Y={ay:+.2f} Z={az:+.2f} | "
                  f"Gyro (deg/s) X={gx:+7.1f} Y={gy:+7.1f} Z={gz:+7.1f} | "
                  f"Temp {temp:.1f} C")
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        bus.close()


if __name__ == "__main__":
    main()
