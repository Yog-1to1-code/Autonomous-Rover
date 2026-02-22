# =============================================================================
# motor_controller.py – BTS7960 Motor Driver Abstraction
# Tank-drive: 2× BTS7960 modules (one per side: left pair + right pair)
# =============================================================================
#
# BTS7960 wiring per module:
#   L_EN & R_EN → tied together → one GPIO enable pin
#   RPWM        → PWM signal for FORWARD rotation
#   LPWM        → PWM signal for REVERSE rotation
#
# Direction is controlled by which PWM pin gets the duty cycle;
# the other PWM pin stays at 0.
# =============================================================================

import time
import RPi.GPIO as GPIO
from config import (
    L_EN_L, R_PWM_L, L_PWM_L,   # Left  BTS7960
    L_EN_R, R_PWM_R, L_PWM_R,   # Right BTS7960
    MOTOR_SPEED,
)

# PWM frequency in Hz (BTS7960 supports up to 25 kHz)
_PWM_FREQ = 1000


class MotorController:
    """
    Controls the rover's four N25 12V DC motors via two BTS7960 drivers.

    Left  BTS7960: L_EN_L (enable) + R_PWM_L (forward) + L_PWM_L (reverse)
    Right BTS7960: L_EN_R (enable) + R_PWM_R (forward) + L_PWM_R (reverse)

    Call setup() once after GPIO.setmode(GPIO.BCM).
    Call cleanup() on exit or in a finally block.
    """

    def __init__(self, speed: int = MOTOR_SPEED):
        self.speed = speed   # PWM duty cycle (0–100)
        self._rpwm_l = None  # Left  forward PWM
        self._lpwm_l = None  # Left  reverse PWM
        self._rpwm_r = None  # Right forward PWM
        self._lpwm_r = None  # Right reverse PWM

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    def setup(self):
        # Enable pins
        for pin in (L_EN_L, L_EN_R):
            GPIO.setup(pin, GPIO.OUT)
            GPIO.output(pin, GPIO.HIGH)  # Keep drivers enabled

        # PWM pins
        for pin in (R_PWM_L, L_PWM_L, R_PWM_R, L_PWM_R):
            GPIO.setup(pin, GPIO.OUT)
            GPIO.output(pin, False)

        self._rpwm_l = GPIO.PWM(R_PWM_L, _PWM_FREQ)
        self._lpwm_l = GPIO.PWM(L_PWM_L, _PWM_FREQ)
        self._rpwm_r = GPIO.PWM(R_PWM_R, _PWM_FREQ)
        self._lpwm_r = GPIO.PWM(L_PWM_R, _PWM_FREQ)

        self._rpwm_l.start(0)
        self._lpwm_l.start(0)
        self._rpwm_r.start(0)
        self._lpwm_r.start(0)

    def cleanup(self):
        self.stop()
        for pwm in (self._rpwm_l, self._lpwm_l, self._rpwm_r, self._lpwm_r):
            if pwm:
                pwm.stop()
        # Disable drivers
        GPIO.output(L_EN_L, GPIO.LOW)
        GPIO.output(L_EN_R, GPIO.LOW)

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _set_left(self, forward: bool = True, speed: int = None):
        """Drive left side: PWM on RPWM for forward, LPWM for reverse."""
        spd = speed if speed is not None else self.speed
        if forward:
            self._lpwm_l.ChangeDutyCycle(0)
            self._rpwm_l.ChangeDutyCycle(spd)
        else:
            self._rpwm_l.ChangeDutyCycle(0)
            self._lpwm_l.ChangeDutyCycle(spd)

    def _set_right(self, forward: bool = True, speed: int = None):
        """Drive right side: PWM on RPWM for forward, LPWM for reverse."""
        spd = speed if speed is not None else self.speed
        if forward:
            self._lpwm_r.ChangeDutyCycle(0)
            self._rpwm_r.ChangeDutyCycle(spd)
        else:
            self._rpwm_r.ChangeDutyCycle(0)
            self._lpwm_r.ChangeDutyCycle(spd)

    def _set_left_stopped(self):
        self._rpwm_l.ChangeDutyCycle(0)
        self._lpwm_l.ChangeDutyCycle(0)

    def _set_right_stopped(self):
        self._rpwm_r.ChangeDutyCycle(0)
        self._lpwm_r.ChangeDutyCycle(0)

    # ── Public API ────────────────────────────────────────────────────────────

    def forward(self):
        """Drive both sides forward."""
        self._set_left(forward=True)
        self._set_right(forward=True)

    def reverse(self):
        """Drive both sides backward."""
        self._set_left(forward=False)
        self._set_right(forward=False)

    def stop(self):
        """Immediately stop all motors."""
        self._set_left_stopped()
        self._set_right_stopped()

    def pivot_left(self):
        """
        Pivot left in place:
        Left wheels backward, right wheels forward.
        """
        self._set_left(forward=False)
        self._set_right(forward=True)

    def pivot_right(self):
        """
        Pivot right in place:
        Left wheels forward, right wheels backward.
        """
        self._set_left(forward=True)
        self._set_right(forward=False)

    # ── Gyro-assisted rotation ────────────────────────────────────────────────

    def rotate_by_degrees(self, degrees: float, direction: str, gyro) -> None:
        """
        Rotate the rover by `degrees` in `direction` ('left' or 'right').
        Uses MPU-6050 gyro feedback for accuracy.

        Args:
            degrees:   Target rotation in degrees (positive value).
            direction: 'left' or 'right'.
            gyro:      An MPU6050 instance with reset_angle() and update_angle().
        """
        gyro.reset_angle()

        if direction == "left":
            self.pivot_left()
        else:
            self.pivot_right()

        target = abs(degrees)
        while True:
            current = abs(gyro.update_angle())
            if current >= target:
                break
            time.sleep(0.005)  # 5 ms update loop

        self.stop()
