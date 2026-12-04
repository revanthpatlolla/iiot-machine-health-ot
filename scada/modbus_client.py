#!/usr/bin/env python3
"""Simple SCADA-style client: read vibration registers from the Pi over Modbus TCP."""
import time
from pymodbus.client import ModbusTcpClient

PI_IP = "192.168.1.46"
STATUS = ["NORMAL", "WARNING", "ALARM"]


def main():
    client = ModbusTcpClient(PI_IP, port=502)
    if not client.connect():
        print("Could not connect to", PI_IP)
        return
    print(f"Connected to Modbus server at {PI_IP}. Press Ctrl+C to stop.\n")
    try:
        while True:
            rr = client.read_holding_registers(address=0, count=4)
            if rr.isError():
                print("Read error:", rr)
            else:
                rms = rr.registers[0] / 10000.0
                state = rr.registers[1]
                temp = rr.registers[2] / 10.0
                alarm = rr.registers[3] / 10000.0
                label = STATUS[state] if state < len(STATUS) else "?"
                print(f"RMS {rms:.4f} g  [{label:7}]  Temp {temp:.1f} C  "
                      f"Alarm at {alarm:.4f} g")
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        client.close()


if __name__ == "__main__":
    main()
