# =============================================================================
# sensors.py – Sensor Abstractions
# Covers: HC-SR04 Ultrasonic | IR (digital) | MPU-6050 Gyroscope
# =============================================================================

import time
import smbus2
import RPi.GPIO as GPIO
from config import (
    TRIG_LEFT, ECHO_LEFT, TRIG_RIGHT, ECHO_RIGHT,
    IR_LEFT, IR_RIGHT,
    MPU6050_ADDR, I2C_BUS,
    ULTRASONIC_TIMEOUT,
)

# ── HC-SR04 Ultrasonic Sensor ─────────────────────────────────────────────────

class UltrasonicSensor:
    """
    Measures distance in centimetres using a single HC-SR04.
    Call setup() once after GPIO.setmode() has been called.
    """

    def __init__(self, trig_pin: int, echo_pin: int, name: str = ""):
        self.trig = trig_pin
        self.echo = echo_pin
        self.name = name

    def setup(self):
        GPIO.setup(self.trig, GPIO.OUT)
        GPIO.setup(self.echo, GPIO.IN)
        GPIO.output(self.trig, False)
        time.sleep(0.02)  # Sensor settle time

    def read_distance(self) -> float:
        """Return distance in cm. Returns 999.0 on timeout (no echo)."""
        # Send 10 µs pulse
        GPIO.output(self.trig, True)
        time.sleep(0.00001)
        GPIO.output(self.trig, False)

        deadline = time.time() + ULTRASONIC_TIMEOUT

        # Wait for ECHO to go HIGH
        while GPIO.input(self.echo) == 0:
            if time.time() > deadline:
                return 999.0
        pulse_start = time.time()

        # Wait for ECHO to go LOW
        while GPIO.input(self.echo) == 1:
            if time.time() > deadline:
                return 999.0
        pulse_end = time.time()

        # Speed of sound = 34300 cm/s; divide by 2 for return trip
        distance = (pulse_end - pulse_start) * 34300 / 2
        return round(distance, 1)


# ── IR Sensor (downward-facing, pothole detection) ────────────────────────────

class IRSensor:
    """
    Reads a digital IR proximity sensor.
    Convention:
        GPIO.LOW  (0) → surface detected  → normal ground
        GPIO.HIGH (1) → no surface        → pothole / drop detected
    """

    def __init__(self, pin: int, name: str = ""):
        self.pin  = pin
        self.name = name

    def setup(self):
        GPIO.setup(self.pin, GPIO.IN)

    def pothole_detected(self) -> bool:
        """Returns True if no surface is detected (pothole/drop)."""
        return GPIO.input(self.pin) == GPIO.HIGH


# ── MPU-6050 Gyroscope ────────────────────────────────────────────────────────

# MPU-6050 register addresses
_PWR_MGMT_1   = 0x6B
_GYRO_CONFIG  = 0x1B
_GYRO_ZOUT_H  = 0x47

# Full-scale range ±250 °/s → sensitivity = 131 LSB per °/s
_GYRO_SENSITIVITY = 131.0


class MPU6050:
    """
    Reads the Z-axis gyroscope from the MPU-6050 via I2C.
    Used to measure rover yaw (rotation angle) for precise turns.

    Usage:
        gyro = MPU6050()
        gyro.setup()
        gyro.reset_angle()
        while abs(gyro.get_angle()) < 45:
            time.sleep(0.01)
    """

    def __init__(self, address: int = MPU6050_ADDR, bus: int = I2C_BUS):
        self.address   = address
        self.bus       = smbus2.SMBus(bus)
        self._angle    = 0.0
        self._last_t   = None

    def setup(self):
        """Wake up the MPU-6050 and configure gyro range."""
        # Clear sleep bit
        self.bus.write_byte_data(self.address, _PWR_MGMT_1, 0x00)
        # Set gyro full-scale range to ±250 °/s (default, most precise)
        self.bus.write_byte_data(self.address, _GYRO_CONFIG, 0x00)
        time.sleep(0.1)

    def _read_raw_gyro_z(self) -> float:
        """Read raw 16-bit signed gyro Z value."""
        high = self.bus.read_byte_data(self.address, _GYRO_ZOUT_H)
        low  = self.bus.read_byte_data(self.address, _GYRO_ZOUT_H + 1)
        value = (high << 8) | low
        if value > 32767:
            value -= 65536
        return value / _GYRO_SENSITIVITY  # Convert to °/s

    def reset_angle(self):
        """Reset accumulated yaw angle to zero. Call before each rotation."""
        self._angle = 0.0
        self._last_t = time.time()

    def update_angle(self) -> float:
        """
        Integrate gyro Z reading over elapsed time to get cumulative angle.
        Returns the running total yaw in degrees (positive = CW, negative = CCW).
        Call this in a tight loop during rotation.
        """
        now  = time.time()
        dt   = now - self._last_t
        self._last_t = now
        self._angle += self._read_raw_gyro_z() * dt
        return self._angle

    def get_angle(self) -> float:
        """Return last computed angle without updating."""
        return self._angle


# ── Convenience factory ───────────────────────────────────────────────────────

def build_sensors():
    """
    Instantiate and set up all sensors.
    GPIO.setmode(GPIO.BCM) must be called before this.
    Returns (ultrasonic_left, ultrasonic_right, ir_left, ir_right, mpu)
    """
    ul = UltrasonicSensor(TRIG_LEFT,  ECHO_LEFT,  name="US_LEFT")
    ur = UltrasonicSensor(TRIG_RIGHT, ECHO_RIGHT, name="US_RIGHT")
    il = IRSensor(IR_LEFT,  name="IR_LEFT")
    ir = IRSensor(IR_RIGHT, name="IR_RIGHT")
    mp = MPU6050()

    ul.setup()
    ur.setup()
    il.setup()
    ir.setup()
    mp.setup()

    return ul, ur, il, ir, mp
