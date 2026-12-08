
# Smart Medication Cabinet Security System
# ESP32 - MicroPython

import time

# System settings
MAX_FAILED_ATTEMPTS = 3
LOCKOUT_SECONDS = 30

# Security state
failed_attempts = 0
is_locked = True
is_in_lockout = False


def display_startup():
    """Display the system startup message."""
    print("================================")
    print(" SMART MEDICATION CABINET")
    print(" Security System Starting...")
    print("================================")


def main():
    """Main program entry point."""
    display_startup()
    print("System initialized.")
    print("Waiting for hardware setup...")


main()
