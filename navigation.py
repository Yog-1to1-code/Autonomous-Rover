# =============================================================================
# navigation.py – Obstacle & Pothole Avoidance Logic
# =============================================================================

import time
import logging
from collections import deque
from config import (
    OBSTACLE_DIST_CM, REVERSE_DURATION, ROTATE_DEGREES,
)

logger = logging.getLogger("rover.navigation")

# Shared log deque – populated here, consumed by the Flask dashboard
log_queue: deque = deque()


def _log(message: str):
    """Log to Python logger AND push to dashboard queue."""
    logger.info(message)
    log_queue.append(message)


class Navigator:
    """
    High-level navigation controller.

    Reads sensor data, decides the rover's action each cycle, and
    drives the motors accordingly. All decisions are logged to
    `log_queue` for real-time display on the web dashboard.

    Decision table:
    ┌────────────────────────────────┬──────────────────────────────────────┐
    │ Trigger                        │ Action                               │
    ├────────────────────────────────┼──────────────────────────────────────┤
    │ Left ultrasonic only           │ Reverse → rotate 45° RIGHT           │
    │ Right ultrasonic only          │ Reverse → rotate 45° LEFT            │
    │ Both ultrasonics               │ Reverse → rotate 45° LEFT (default)  │
    │ Left IR pothole only           │ Reverse → rotate 45° RIGHT           │
    │ Right IR pothole only          │ Reverse → rotate 45° LEFT            │
    │ Both IR potholes               │ Reverse → rotate 45° LEFT (default)  │
    │ Clear path                     │ Move FORWARD                         │
    └────────────────────────────────┴──────────────────────────────────────┘
    """

    def __init__(self, us_left, us_right, ir_left, ir_right, gyro, motors):
        self.us_left  = us_left
        self.us_right = us_right
        self.ir_left  = ir_left
        self.ir_right = ir_right
        self.gyro     = gyro
        self.motors   = motors
        self._state   = "INIT"

    # ── Sensor reads ──────────────────────────────────────────────────────────

    def _obstacle_flags(self):
        """Returns (left_blocked, right_blocked) from ultrasonic sensors."""
        dl = self.us_left.read_distance()
        dr = self.us_right.read_distance()
        _log(f"[ULTRASONIC] L={dl:.1f} cm  R={dr:.1f} cm  (threshold={OBSTACLE_DIST_CM} cm)")
        return dl < OBSTACLE_DIST_CM, dr < OBSTACLE_DIST_CM

    def _pothole_flags(self):
        """Returns (left_hole, right_hole) from IR sensors."""
        lh = self.ir_left.pothole_detected()
        rh = self.ir_right.pothole_detected()
        if lh or rh:
            _log(f"[IR] Pothole detected – LEFT={'YES' if lh else 'no'}  RIGHT={'YES' if rh else 'no'}")
        return lh, rh

    # ── Evasion ───────────────────────────────────────────────────────────────

    def _evade(self, direction: str, reason: str):
        """
        Standard evasion sequence:
        1. Reverse for REVERSE_DURATION seconds
        2. Rotate ROTATE_DEGREES in `direction`
        """
        _log(f"[EVADE] {reason} → reversing then rotating {ROTATE_DEGREES}° {direction.upper()}")
        self._state = f"EVADING_{direction.upper()}"

        self.motors.reverse()
        time.sleep(REVERSE_DURATION)
        self.motors.stop()
        time.sleep(0.1)

        self.motors.rotate_by_degrees(ROTATE_DEGREES, direction, self.gyro)
        time.sleep(0.1)

        _log(f"[EVADE] Rotation complete. Resuming forward.")

    # ── Main step ─────────────────────────────────────────────────────────────

    def run_step(self) -> str:
        """
        Execute one navigation decision cycle.
        Priority: obstacles (ultrasonic) > potholes (IR) > forward.
        Returns the current state string for external logging.
        """
        # ── 1. Check ultrasonic obstacles ─────────────────────────────────────
        obs_l, obs_r = self._obstacle_flags()

        if obs_l and obs_r:
            self.motors.stop()
            self._evade("left", "OBSTACLE – both sensors blocked")
            return self._state

        if obs_l:
            self.motors.stop()
            self._evade("right", "OBSTACLE – left sensor blocked")
            return self._state

        if obs_r:
            self.motors.stop()
            self._evade("left", "OBSTACLE – right sensor blocked")
            return self._state

        # ── 2. Check IR potholes ──────────────────────────────────────────────
        pit_l, pit_r = self._pothole_flags()

        if pit_l and pit_r:
            self.motors.stop()
            self._evade("left", "POTHOLE – both IR sensors triggered")
            return self._state

        if pit_l:
            self.motors.stop()
            self._evade("right", "POTHOLE – left IR triggered")
            return self._state

        if pit_r:
            self.motors.stop()
            self._evade("left", "POTHOLE – right IR triggered")
            return self._state

        # ── 3. Clear path – move forward ──────────────────────────────────────
        if self._state != "FORWARD":
            _log("[FORWARD] Path clear – moving forward")
            self._state = "FORWARD"

        self.motors.forward()
        return self._state
