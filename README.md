# Smart Medication Cabinet Security System

## Project Description

The Smart Medication Cabinet Security System is an ESP32-based prototype designed to improve medication storage security through PIN authentication, physical access control, and remote status monitoring.

The system uses a keypad to enter an access PIN, a servo motor to control a simulated cabinet lock, and an OLED display to provide local feedback. It also connects to Wi-Fi and hosts a web dashboard that displays cabinet status, failed access attempts, and recent system activity.

This project demonstrates embedded systems, access control, hardware integration, and network communication using MicroPython.

## Current Features

- ESP32 programmed using MicroPython
- Keypad-based PIN authentication
- SG90 servo motor for locking and unlocking
- Failed PIN attempt tracking
- Temporary lockout after three incorrect PIN attempts
- OLED display showing cabinet and authentication status
- Wi-Fi connectivity
- ESP32-hosted web dashboard accessible through a browser
- Live cabinet status monitoring
- Recent activity and security event display
- Persistent event logging that retains history after a program restart

## Hardware

- ESP32 development board
- Keypad (connected keys 7 and 8)
- SG90 servo motor
- OLED I2C display

## Software and Tools

- MicroPython
- Python
- VS Code
- WSL Ubuntu
- Git
- GitHub
- MicroPython socket networking

## Project Files

| File | Purpose |
|---|---|
| `main_web.py` | Main integrated security system and web server |
| `ssd1306.py` | OLED display driver |
| `wifi_config.py` | Local Wi-Fi configuration (excluded from GitHub) |
| `README.md` | Project documentation |

## Current Project Status

The integrated prototype has been implemented and tested.

Testing has confirmed successful PIN authentication, access denial, temporary lockout, servo operation, OLED status updates, Wi-Fi connectivity, web dashboard operation, and persistent event logging after restarting the program.

## Running the Project

1. Install MicroPython on the ESP32.
2. Create a local `wifi_config.py` file containing the Wi-Fi credentials.
3. Transfer `ssd1306.py` and `main_web.py` to the ESP32.
4. Run `main_web.py`.
5. Open the ESP32's assigned IP address in a web browser connected to the same network.

**Note:** This is an educational prototype and should not be used as a substitute for a certified medication storage security device.