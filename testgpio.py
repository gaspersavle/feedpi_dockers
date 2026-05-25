#!/usr/bin/env python3
from gpiozero import Device
from gpiozero.pins.rpigpio import RPiGPIOFactory

Device.pin_factory = RPiGPIOFactory()

import os
import time
import subprocess
import sys

REFRESH = 0.1  # seconds (10 Hz)

# BCM pin → logical name
PIN_NAMES = {
    # ScrewDriverPneumaticNode
    18: "vacuum (OUT)",
    22: "lower_screwdriver (OUT)",
    23: "bit_engage (OUT)",

    # AuxPneumaticsNode
    25: "tc_table_p1 (OUT)",
    9:  "tc_table_p0 (OUT)",
    11: "tc_table (OUT)",
    10: "tc_robot (OUT)",

    # ScrewFeederNode outputs
    2:  "blow_screw (OUT)",
    3:  "ET-cyl (OUT)",
    14: "LT-cyl (OUT)",
    15: "ST-air (OUT)",
    21: "vibrator_enable (OUT)",

    # ScrewFeederNode sensors
    7:  "ITS-sensor (IN)",
    6:  "LTS-sensor (IN)",
    5:  "OTS-sensor (IN)",
    12: "ET-wp-sensor (IN)",
    16: "CLS-sensor (IN)",
    20: "ET-hp-sensor (IN)",
    26: "ETS-sensor (IN)",
}

INPUT_PINS = {p for p, n in PIN_NAMES.items() if "(IN)" in n}


# ------------------------------------------------------------
# Low-level sanity checks
# ------------------------------------------------------------
def print_system_info():
    print("=" * 80)
    print(" GPIO / SYSTEM SANITY CHECK")
    print("=" * 80)

    print(f"Python version : {sys.version.split()[0]}")
    print(f"UID / GID      : {os.getuid()} / {os.getgid()}")

    # gpiozero backend
    try:
        from gpiozero import Device
        print(f"gpiozero Device.pin_factory : {Device.pin_factory}")
    except Exception as e:
        print(f"gpiozero import FAILED     : {e}")

    # RPi.GPIO availability
    try:
        import RPi.GPIO as GPIO
        print("RPi.GPIO                  : OK")
    except Exception as e:
        print(f"RPi.GPIO                  : MISSING ({e})")

    # gpiomem access
    if os.path.exists("/dev/gpiomem"):
        st = os.stat("/dev/gpiomem")
        print(f"/dev/gpiomem              : PRESENT (mode {oct(st.st_mode)})")
    else:
        print("/dev/gpiomem              : MISSING")

    print("=" * 80)
    input("Press ENTER to start live GPIO monitoring...")
    print()


# ------------------------------------------------------------
# GPIO helpers
# ------------------------------------------------------------
def force_pullups():
    """Force all input pins to INPUT + PULL-UP."""
    for pin in INPUT_PINS:
        subprocess.run(
            ["raspi-gpio", "set", str(pin), "ip", "pu"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )


def get_gpio_state():
    result = subprocess.run(
        ["raspi-gpio", "get"],
        capture_output=True,
        text=True
    )
    states = {}
    for line in result.stdout.splitlines():
        if line.startswith("GPIO"):
            bcm = int(line.split()[1].strip(":"))
            states[bcm] = line
    return states


def colorize(line):
    line = line.replace("level=1", "\033[92mlevel=1 (HIGH)\033[0m")
    line = line.replace("level=0", "\033[91mlevel=0 (LOW)\033[0m")
    line = line.replace("func=INPUT", "\033[93mINPUT\033[0m")
    line = line.replace("func=OUTPUT", "\033[94mOUTPUT\033[0m")
    line = line.replace("pull=UP", "\033[96mpull=UP\033[0m")
    line = line.replace("pull=DOWN", "\033[95mpull=DOWN\033[0m")
    line = line.replace("pull=NONE", "\033[90mpull=NONE\033[0m")
    return line


# ------------------------------------------------------------
# Main monitor loop
# ------------------------------------------------------------
def monitor():
    print_system_info()
    force_pullups()

    while True:
        os.system("clear")
        print("=" * 90)
        print(" RASPBERRY PI GPIO MONITOR — BCM MODE — FULL DIAGNOSTICS")
        print("=" * 90)
        print("Legend: HIGH  LOW  INPUT  OUTPUT  pull=UP/DOWN/NONE")
        print("-" * 90)

        states = get_gpio_state()

        for bcm in sorted(PIN_NAMES):
            name = PIN_NAMES[bcm]
            raw = states.get(bcm, f"GPIO {bcm}: <no data>")
            print(f"BCM {bcm:>2} | {name:<30} | {colorize(raw)}")

        print("-" * 90)
        print(f"Refresh: {REFRESH}s | Ctrl+C to exit")
        print("=" * 90)

        time.sleep(REFRESH)


if __name__ == "__main__":
    try:
        monitor()
    except KeyboardInterrupt:
        print("\nMonitoring stopped.")

