# Smart Medication Cabinet Security System
# ESP32 - MicroPython

import time
import network
import socket
from machine import Pin, PWM, I2C
import ssd1306
from wifi_config import WIFI_SSID, WIFI_PASSWORD

# -----------------------------
# SYSTEM SETTINGS
# -----------------------------

MAX_FAILED_ATTEMPTS = 3
LOCKOUT_SECONDS = 30
ACCESS_PIN = "7777"

EVENT_FILE = "cabinet_events.txt"
ERROR_FILE = "cabinet_errors.txt"

failed_attempts = 0
is_locked = True
is_in_lockout = False
lockout_until = 0

entered_pin = ""
key_down = False
last_key_time = 0

recent_events = []

# -----------------------------
# OLED DISPLAY
# -----------------------------

i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=400000)
oled = ssd1306.SSD1306_I2C(128, 64, i2c)


def show_display(line1, line2="", line3=""):
    oled.fill(0)

    for index, line in enumerate([line1, line2, line3]):
        if line:
            x = max(0, (16 - len(line)) * 4)
            oled.text(line, x, 8 + index * 18)

    oled.show()


# -----------------------------
# SERVO
# -----------------------------

SERVO_PIN = 18
SERVO_LOCKED_ANGLE = 0
SERVO_UNLOCKED_ANGLE = 90

servo = PWM(Pin(SERVO_PIN), freq=50)


def move_servo(angle):
    duty = int(1638 + (angle / 180) * (8192 - 1638))
    servo.duty_u16(duty)


# -----------------------------
# EVENT AND ERROR LOGGING
# -----------------------------

def log_error(message):
    entry = "{} - {}".format(time.time(), message)

    print("SYSTEM ERROR:", message)

    try:
        with open(ERROR_FILE, "a") as file:
            file.write(entry + "\n")
    except Exception as error:
        print("ERROR LOG FAILURE:", error)


def log_event(message):
    global recent_events

    entry = "{} - {}".format(time.time(), message)

    print("EVENT:", message)

    try:
        with open(EVENT_FILE, "a") as file:
            file.write(entry + "\n")
    except Exception as error:
        log_error("Event logging failed: " + str(error))

    recent_events.append(entry)
    recent_events = recent_events[-10:]


def load_events():
    global recent_events

    try:
        with open(EVENT_FILE, "r") as file:
            recent_events = file.readlines()[-10:]
    except OSError:
        recent_events = []


# -----------------------------
# CABINET LOCK CONTROL
# -----------------------------

def unlock_cabinet():
    global is_locked

    move_servo(SERVO_UNLOCKED_ANGLE)
    is_locked = False

    show_display("ACCESS GRANTED", "CABINET OPEN")
    log_event("ACCESS GRANTED")


def lock_cabinet():
    global is_locked

    move_servo(SERVO_LOCKED_ANGLE)
    is_locked = True

    show_display("MED CABINET", "LOCKED", "ENTER PIN")
    log_event("CABINET LOCKED")


# -----------------------------
# LOCKOUT MANAGEMENT
# -----------------------------

def check_lockout():
    global is_in_lockout, failed_attempts

    if is_in_lockout:
        if time.time() >= lockout_until:
            is_in_lockout = False
            failed_attempts = 0

            lock_cabinet()
            log_event("LOCKOUT ENDED")

            return False

        return True

    return False


# -----------------------------
# PIN AUTHENTICATION
# -----------------------------

def authenticate_pin(pin):
    global failed_attempts
    global is_in_lockout, lockout_until

    if check_lockout():
        return

    if pin == ACCESS_PIN:
        failed_attempts = 0
        unlock_cabinet()

    else:
        failed_attempts += 1

        lock_cabinet()

        show_display("ACCESS DENIED", "TRY AGAIN")
        log_event("ACCESS DENIED")

        print("Failed attempts:", failed_attempts)

        if failed_attempts >= MAX_FAILED_ATTEMPTS:
            is_in_lockout = True
            lockout_until = time.time() + LOCKOUT_SECONDS

            show_display("SYSTEM LOCKOUT", "WAIT 30 SECONDS")
            log_event("SECURITY LOCKOUT ACTIVATED")


# -----------------------------
# KEYPAD INITIALIZATION
# -----------------------------

row = Pin(14, Pin.OUT)
column_1 = Pin(26, Pin.IN, Pin.PULL_DOWN)
column_2 = Pin(25, Pin.IN, Pin.PULL_DOWN)

row.value(0)


def read_keypad():
    global entered_pin, key_down, last_key_time

    row.value(1)

    pressed_key = None

    if column_1.value():
        pressed_key = "7"
    elif column_2.value():
        pressed_key = "8"

    row.value(0)

    if pressed_key is None:
        key_down = False
        return

    if key_down:
        return

    if time.ticks_diff(time.ticks_ms(), last_key_time) < 150:
        return

    key_down = True
    last_key_time = time.ticks_ms()

    if check_lockout():
        return

    entered_pin += pressed_key

    print("*")
    show_display("ENTER PIN", "*" * len(entered_pin))

    if len(entered_pin) == 4:
        print("Checking PIN...")

        authenticate_pin(entered_pin)
        entered_pin = ""


# -----------------------------
# WI-FI CONNECTION
# -----------------------------

def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    print("Connecting to Wi-Fi...")

    if not wlan.isconnected():
        wlan.connect(WIFI_SSID, WIFI_PASSWORD)

        start_time = time.time()

        while not wlan.isconnected():
            if time.time() - start_time >= 20:
                raise RuntimeError("Wi-Fi connection timed out")

            time.sleep(1)

    ip_address = wlan.ifconfig()[0]

    print("Wi-Fi connected!")
    print("ESP32 IP address:", ip_address)

    return wlan, ip_address


# -----------------------------
# WEB DASHBOARD
# -----------------------------

def create_dashboard():

    if is_locked:
        cabinet_status = "LOCKED"
        status_color = "green"
    else:
        cabinet_status = "UNLOCKED"
        status_color = "red"

    if is_in_lockout:
        security_status = "SYSTEM LOCKOUT"
    else:
        security_status = "NORMAL"

    event_items = ""

    for event in reversed(recent_events):
        safe_event = (
            event.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )
        event_items += "<li>{}</li>".format(safe_event)

    if not event_items:
        event_items = "<li>No activity recorded yet.</li>"

    page = """<!DOCTYPE html>
<html>
<head>
    <title>Smart Medication Cabinet</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta http-equiv="refresh" content="3">

    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f2f4f7;
            text-align: center;
            padding: 20px;
        }

        .panel {
            background: white;
            padding: 25px;
            margin: 15px auto;
            max-width: 500px;
            border-radius: 12px;
        }

        h1 {
            color: #243b53;
        }

        .status {
            color: %s;
            font-size: 26px;
            font-weight: bold;
        }

        ul {
            text-align: left;
            line-height: 1.8;
            overflow-wrap: anywhere;
        }
    </style>
</head>

<body>

<div class="panel">
    <h1>Smart Medication Cabinet</h1>
    <p>Security Dashboard</p>
    <p class="status">%s</p>
    <p>Cabinet Status</p>
</div>

<div class="panel">
    <h2>Security Information</h2>
    <p>Failed PIN Attempts: %s</p>
    <p>Security Status: %s</p>
</div>

<div class="panel">
    <h2>Recent Activity</h2>
    <ul>%s</ul>
</div>

<p>ESP32 Dashboard | Refreshes every 3 seconds</p>

</body>
</html>
""" % (
        status_color,
        cabinet_status,
        failed_attempts,
        security_status,
        event_items
    )

    return page


# -----------------------------
# WEB SERVER
# -----------------------------

def start_web_server():

    server = socket.socket()
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    server.bind(("0.0.0.0", 80))
    server.listen(2)
    server.settimeout(0.05)

    print("Web server started on port 80.")

    return server


def handle_browser(server):

    client = None

    try:
        client, address = server.accept()

        print("Browser connected:", address)

        client.settimeout(2)
        client.recv(1024)

        page = create_dashboard()
        body = page.encode()

        header = (
            "HTTP/1.1 200 OK\r\n"
            "Content-Type: text/html; charset=utf-8\r\n"
            "Connection: close\r\n"
            "Content-Length: {}\r\n"
            "\r\n"
        ).format(len(body))

        client.sendall(header.encode())
        client.sendall(body)

    except OSError:
        pass

    except Exception as error:
        log_error("Web server error: " + str(error))

    finally:
        if client:
            try:
                client.close()
            except Exception:
                pass


# -----------------------------
# MAIN PROGRAM
# -----------------------------

def main():

    load_events()

    print("==============================")
    print("SMART MEDICATION CABINET")
    print("==============================")

    show_display("MED CABINET", "STARTING...")

    move_servo(SERVO_LOCKED_ANGLE)

    try:
        wlan, ip_address = connect_wifi()

    except Exception as error:
        log_error("Wi-Fi startup failed: " + str(error))
        show_display("WI-FI ERROR", "CHECK NETWORK")
        raise

    try:
        server = start_web_server()

    except Exception as error:
        log_error("Web server startup failed: " + str(error))
        raise

    log_event("SYSTEM STARTED")
    show_display("MED CABINET", "LOCKED", "ENTER PIN")

    print("Dashboard: http://" + ip_address)
    print("Keypad ready.")
    print("Waiting for activity...")

    try:
        while True:
            check_lockout()
            read_keypad()
            handle_browser(server)
            time.sleep(0.02)

    except KeyboardInterrupt:
        print("System stopped.")

    except Exception as error:
        log_error("Main program error: " + str(error))
        raise

    finally:
        server.close()
        print("Web server closed.")


main()
