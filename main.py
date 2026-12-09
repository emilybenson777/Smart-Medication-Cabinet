
# Smart Medication Cabinet Security System
# ESP32 - MicroPython

import time
from machine import Pin, PWM
# System settings
MAX_FAILED_ATTEMPTS = 3
LOCKOUT_SECONDS = 30
ACCESS_PIN = "7777"  # Temporary demonstration PIN
# Security state
failed_attempts = 0
is_locked = True
is_in_lockout = False
lockout_until = 0
# Servo settings
SERVO_PIN = 18
SERVO_LOCKED_ANGLE = 0
SERVO_UNLOCKED_ANGLE = 90
# Servo initialization
servo = PWM(Pin(SERVO_PIN), freq=50)


def move_servo(angle):
    """Move the servo to the requested angle."""
    duty = int(1638 + (angle / 180) * (8192 - 1638))
    servo.duty_u16(duty)


def unlock_cabinet():
    """Move servo to the unlocked position."""
    global is_locked

    move_servo(SERVO_UNLOCKED_ANGLE)
    is_locked = False
    print("ACCESS GRANTED - CABINET UNLOCKED")


def lock_cabinet():
    """Move servo to the locked position."""
    global is_locked

    move_servo(SERVO_LOCKED_ANGLE)
    is_locked = True
    print("CABINET LOCKED")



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
        unlock_cabinet()
        return True

    failed_attempts += 1
    lock_cabinet()

    print("ACCESS DENIED")
    print("Failed attempts:", failed_attempts)

    if failed_attempts >= MAX_FAILED_ATTEMPTS:
        is_in_lockout = True
        lockout_until = time.time() + LOCKOUT_SECONDS
        print("TOO MANY ATTEMPTS. LOCKOUT ACTIVATED.")

    return False

def read_keypad():
    """Read a four-digit PIN from the 2x2 keypad setup."""

    rows = [
        Pin(14, Pin.OUT),
        Pin(27, Pin.OUT)
    ]

    columns = [
        Pin(26, Pin.IN, Pin.PULL_DOWN),
        Pin(25, Pin.IN, Pin.PULL_DOWN)
    ]

    keys = [
        ["7", "8"],
        ["*", "0"]
    ]

    entered_pin = ""

    print("Enter your 4-key PIN:")

    while len(entered_pin) < 4:

        if check_lockout():
            time.sleep(0.5)
            continue

        pressed_key = None

        for r in range(2):
            rows[r].value(1)

            for c in range(2):
                if columns[c].value() == 1:
                    pressed_key = keys[r][c]

                    # Wait for the key to be released
                    while columns[c].value() == 1:
                        time.sleep(0.02)

                    time.sleep(0.15)
                    break

            rows[r].value(0)

            if pressed_key is not None:
                break

        if pressed_key is not None:
            entered_pin += pressed_key
            print("*")

    print("Checking PIN...")
    authenticate_pin(entered_pin)

def main():
    """Main program entry point."""

    display_startup()
    lock_cabinet()

    print("System initialized.")
    print("Keypad ready.")

    while True:
        read_keypad()


main()
