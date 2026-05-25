#!/usr/bin/env python3
import os
import time
import subprocess
import sys

# ==============================
# Configuration
# ==============================
REFRESH = 0.1        # seconds (10 Hz)
BCM_PINS = range(0, 28)  # BCM GPIO 0–27


# ==============================
# Force gpiozero backend
# ==============================
from gpiozero import Device
from gpiozero.pins.rpigpio import RPiGPIOFactory

Device.pin_factory = RPiGPIOFactory()


# ==============================
# System sanity check
# ==============================
def print_system_info():
    print("=" * 80)
    print(" GPIO / SYSTEM SANITY CHECK — ALL PINS TEST")
    print("=" * 80)

    print(f"Python version : {sys.version.split()[0]}")
    print(f"UID / GID      : {os.getuid()} / {os.getgid()}")

    print(f"gpiozero Device.pin_factory : {Device.pin_factory}")

    try:
        import RPi.GPIO
        print("RPi.GPIO                  : OK")
    except Exception as e:
        print(f"RPi.GPIO                  : MISSING ({e})")

    if os.path.exists("/dev/gpiomem"):
        st = os.stat("/dev/gpiomem")
        print(f"/dev/gpiomem              : PRESENT (mode {oct(st.st_mode)})")
    else:
        print("/dev/gpiomem              : MISSING")

    print("=" * 80)
    input("Press ENTER to start ALL-PIN GPIO monitoring...")
    print()


# ==============================
# GPIO helpers
# ==============================
def force_all_pullups():
    """Force all BCM pins to INPUT + PULL-UP."""
    for pin in BCM_PINS:
        subprocess.run(
            ["raspi-gpio", "set", str(pin), "ip", "pu"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )


def get_gpio_states():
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


# ==============================
# Main loop
# ==============================
def monitor_all_pins():
    print_system_info()
    force_all_pullups()

    while True:
        os.system("clear")
        print("=" * 90)
        print(" RASPBERRY PI GPIO — ALL BCM PINS LIVE TEST")
        print("=" * 90)
        print(" All pins forced to INPUT + PULL-UP")
        print(" Touch any BCM pin to GND → it should go LOW immediately")
        print("-" * 90)

        states = get_gpio_states()

        for bcm in BCM_PINS:
            raw = states.get(bcm, f"GPIO {bcm}: <no data>")
            print(f"BCM {bcm:>2} | {colorize(raw)}")

        print("-" * 90)
        print(f"Refresh: {REFRESH}s | Ctrl+C to exit")
        print("=" * 90)

        time.sleep(REFRESH)


if __name__ == "__main__":
    try:
        monitor_all_pins()
    except KeyboardInterrupt:
        print("\nMonitoring stopped.")

