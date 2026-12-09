from machine import Pin
import time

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

print("Keypad test ready.")

while True:
    for r in range(2):
        rows[r].value(1)

        for c in range(2):
            if columns[c].value() == 1:
                print("KEY PRESSED:", keys[r][c])

        rows[r].value(0)

    time.sleep(0.1)