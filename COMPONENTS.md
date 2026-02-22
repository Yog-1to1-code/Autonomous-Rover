# Autonomous Rover – Compatible Components List

> All components listed are verified compatible with **Raspberry Pi 4 Model B**
> and the software in this project.

---

## 🧠 Main Controller

| # | Component | Model | Key Specs | Notes |
|---|-----------|-------|-----------|-------|
| 1 | Single-Board Computer | **Raspberry Pi 4 Model B** (4 GB / 8 GB RAM) | ARM Cortex-A72 @ 1.8 GHz, 40-pin GPIO, I2C, UART, USB 3.0, dual-band Wi-Fi | Main processing unit |

---

## 📡 Sensors

| # | Component | Compatible Models | Key Specs | Notes |
|---|-----------|------------------|-----------|-------|
| 2 | Ultrasonic Distance Sensor (×2) | **HC-SR04** | 2–400 cm range, 5 V, 15° beam angle, ~1 cm accuracy | Front-facing; one per side |
| 3 | IR Proximity / Line Sensor (×2) | **TCRT5000** · **LM393-based IR module** · **FC-51** | Digital output, 5 V, adjustable sensitivity via potentiometer | Downward-facing for pothole detection |
| 4 | IMU / Gyroscope | **MPU-6050** (GY-521 breakout) | 6-axis (3-axis gyro + 3-axis accel), I2C (0x68/0x69), 3.3 V / 5 V tolerant | Yaw integration for precise turning |

---

## ⚙️ Motor System

| # | Component | Compatible Models | Key Specs | Notes |
|---|-----------|------------------|-----------|-------|
| 5 | DC Gear Motor (×4) | **N25 12V Micro Gear Motor** | 12 V, metal gearbox | One per wheel; wired in left/right pairs |
| 6 | Motor Driver (×2) | **BTS7960 (43A) High-Power Driver** | 5.5 V–27 V motor supply, up to 43 A, PWM up to 25 kHz | One module for LEFT side, one for RIGHT side |
| 7 | Wheels (×4) | **Rubber wheels (N25 compatible)** | Diameter suited for chassis | Must match motor shaft |

---

## 🔌 Power Supply

| # | Component | Compatible Models | Key Specs | Notes |
|---|-----------|------------------|-----------|-------|
| 8 | Main Battery | **3S Li-Po (11.1 V, ~2200 mAh)** · **12V SLA Battery** | 11.1 V – 12 V | Powers motors via BTS7960 drivers |
| 9 | Pi Power Supply | **5 V 3 A USB-C Power Bank** · **DC-DC Buck Converter (XL4016 / MP1584)** step-down from battery | 5 V @ 3 A min output | Powers Raspberry Pi; use buck converter to draw from same battery |
| 10 | Power Switch | Any **SPST rocker/toggle switch** (rated ≥ 5 A) | — | Master on/off for the rover |

---

## 🔧 Chassis & Connectors

| # | Component | Compatible Models | Notes |
|---|-----------|------------------|-------|
| 11 | Rover Chassis | **4WD Smart Car Chassis** · **Acrylic / Aluminium custom frame** | Must have mounts for 4 motors + space for Pi and sensors |
| 12 | Jumper Wires | Male-to-Female & Female-to-Female (20 cm) | GPIO to sensor/driver connections |
| 13 | Breadboard / PCB | Full-size breadboard · Custom PCB | Prototyping sensor circuits |
| 14 | Logic Level Converter | **BSS138 4-channel** · **TXB0108** | HC-SR04 ECHO pin outputs 5 V; Pi GPIO is 3.3 V — use a divider or level shifter |
| 15 | Resistors | 1 kΩ + 2 kΩ (voltage divider) | Alternative to level converter for HC-SR04 ECHO line |

---

## 📶 Optional / Recommended Add-ons

| # | Component | Model | Purpose |
|---|-----------|-------|---------|
| 16 | Wi-Fi (built-in) | Pi 4 onboard 802.11ac | Access live dashboard from any device on same network |
| 17 | microSD Card | **Samsung / SanDisk 32 GB Class 10 A1** | OS storage for Raspberry Pi OS Lite |
| 18 | Heat Sink + Fan | Pi 4 compatible | Prevent thermal throttling during long runs |
| 19 | Camera Module *(future)* | **Raspberry Pi Camera Module 3** · **OV5647** | For vision-based navigation (future upgrade) |
| 20 | USB-A to USB-C cable | Any quality cable | For initial Pi setup / power fallback |

---

## 🛒 Sourcing Summary

| Component | Where to Buy (India) |
|-----------|----------------------|
| Raspberry Pi 4B | Robu.in · RNTComponent · Element14 India |
| HC-SR04 | Robu.in · Amazon India · eIndia |
| MPU-6050 (GY-521) | Robu.in · Amazon India |
| IR Sensor Module (TCRT5000) | Robu.in · Amazon India |
| BTS7960 Motor Driver | Robu.in · Amazon India |
| N25 12V Gear Motors + Wheels | Robu.in · Amazon India |
| Li-Po Battery 3S / 12V battery | HobbyKing India · Amazon India |
| DC-DC Buck Converter | Robu.in · Amazon India |
| 4WD Chassis Kit | Robu.in · Amazon India |
| Logic Level Converter | Robu.in · Amazon India |

---

*Last updated: February 2026*
