# 🤖 Autonomous Rover

**Antriksh Club | Raspberry Pi 4B**

Autonomous 4-wheel rover with real-time obstacle avoidance, pothole detection, gyro-assisted turning, and a live web dashboard.

---

## Hardware

| Component | Qty | Role |
|-----------|-----|------|
| Raspberry Pi 4B | 1 | Main controller |
| HC-SR04 Ultrasonic Sensor | 2 | Front-facing obstacle detection |
| IR Sensor (digital, downward-facing) | 2 | Pothole / drop detection |
| MPU-6050 | 1 | Gyroscope for precise rotation |
| BTS7960 Motor Driver | 2 | One per side (left/right motor pairs) |
| N25 12V DC Gear Motor + Wheels | 4 | Tank-drive locomotion |

---

## Wiring (BCM Pins)

```
Ultrasonic LEFT    → TRIG=23  ECHO=24
Ultrasonic RIGHT   → TRIG=27  ECHO=22
IR LEFT            → GPIO 17
IR RIGHT           → GPIO 18
MPU-6050           → SDA=2  SCL=3  (I2C1)
BTS7960 LEFT       → EN=5   RPWM=12  LPWM=13
BTS7960 RIGHT      → EN=6   RPWM=19  LPWM=26
```

> Change any pin in `config.py` to match your actual wiring.

---

## Project Structure

```
Autonomous_rover/
├── config.py               # Pin mappings & constants
├── sensors.py              # Ultrasonic / IR / MPU-6050 classes
├── motor_controller.py     # BTS7960 motor abstraction (2 modules)
├── navigation.py           # Obstacle & pothole decision logic
├── main.py                 # Entry point
├── dashboard/
│   ├── app.py              # Flask SSE server
│   └── templates/
│       └── index.html      # Live log dashboard UI
└── requirements.txt
```

---

## Navigation Logic

| Situation | Action |
|-----------|--------|
| Left ultrasonic blocked only | Reverse → rotate **45° right** |
| Right ultrasonic blocked only | Reverse → rotate **45° left** |
| **Both** ultrasonics blocked | Reverse → rotate **45° left** |
| Left IR pothole only | Reverse → rotate **45° right** |
| Right IR pothole only | Reverse → rotate **45° left** |
| Both IR potholes | Reverse → rotate **45° left** |
| Clear path | **Forward** |

---

## Setup & Running

### 1. Enable I2C on the Pi
```bash
sudo raspi-config  # Interface Options → I2C → Enable
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the rover
```bash
python main.py
```

The rover starts driving and the dashboard is available at:
```
http://<rover-ip>:5000
```

Open this in any browser on the same Wi-Fi network.

Press **Ctrl+C** to stop cleanly.

---

## Web Dashboard

- **Live log stream** via Server-Sent Events (SSE) — no refresh needed
- **Colour-coded entries**: 🟢 Forward · 🟡 Evading · 🔴 Obstacle · 🟣 Pothole
- **Per-category counters** at the top
- **Auto-reconnects** if the Pi restarts
- REST fallback: `GET /api/logs` returns all buffered logs as JSON

---

## Tuning (`config.py`)

| Constant | Default | Description |
|----------|---------|-------------|
| `OBSTACLE_DIST_CM` | 25 | Trigger distance for ultrasonics (cm) |
| `REVERSE_DURATION` | 0.6 s | How long to reverse before rotating |
| `ROTATE_DEGREES` | 45 | Rotation angle when evading |
| `MOTOR_SPEED` | 70 | PWM duty cycle (0–100) |
| `LOOP_DELAY` | 0.05 s | Main loop delay |
| `DASHBOARD_PORT` | 5000 | Flask server port |
