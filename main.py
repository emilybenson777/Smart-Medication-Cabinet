
# Smart Medication Cabinet Security System
# ESP32 - MicroPython

import time

# System settings
MAX_FAILED_ATTEMPTS = 3
LOCKOUT_SECONDS = 30
ACCESS_PIN = "2468"  # Temporary demonstration PIN
lockout_until = 0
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
def check_lockout():
    """Check whether the temporary lockout is still active."""
    global is_in_lockout, failed_attempts, is_locked

    if is_in_lockout:
        if time.time() >= lockout_until:
            is_in_lockout = False
            failed_attempts = 0
            is_locked = True
            print("Lockout ended. Try again.")
            return False

        print("SYSTEM LOCKED. Please wait.")
        return True

    return False


def authenticate_pin(entered_pin):
    """Check the entered PIN and manage failed attempts."""
    global failed_attempts, is_locked
    global is_in_lockout, lockout_until

    if check_lockout():
        return False

    if entered_pin == ACCESS_PIN:
        failed_attempts = 0
        is_locked = False
        print("ACCESS GRANTED")
        return True

    failed_attempts += 1
    is_locked = True

    print("ACCESS DENIED")
    print("Failed attempts:", failed_attempts)

    if failed_attempts >= MAX_FAILED_ATTEMPTS:
        is_in_lockout = True
        lockout_until = time.time() + LOCKOUT_SECONDS
        print("TOO MANY ATTEMPTS. LOCKOUT ACTIVATED.")

    return False


def lock_cabinet():
    """Return the system to its locked state."""
    global is_locked

    is_locked = True
    print("Cabinet locked.")

def main():
    """Main program entry point."""
    display_startup()
    print("System initialized.")
    print("Waiting for hardware setup...")


main()
