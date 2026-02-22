# =============================================================================
# main.py – Rover Entry Point
# Starts Flask dashboard in background thread, then runs the navigation loop.
# =============================================================================

import time
import signal
import logging
import threading
import RPi.GPIO as GPIO

from config   import LOOP_DELAY, DASHBOARD_PORT
from sensors  import build_sensors
from motor_controller import MotorController
from navigation import Navigator, log_queue
from dashboard.app import create_app

# ── Logging setup ─────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("rover.main")

# ── Graceful shutdown flag ────────────────────────────────────────────────────
_running = True

def _handle_signal(sig, frame):
    global _running
    logger.info("Shutdown signal received – stopping rover.")
    _running = False

signal.signal(signal.SIGINT,  _handle_signal)
signal.signal(signal.SIGTERM, _handle_signal)


def _start_dashboard(app):
    """Run Flask in a daemon thread (non-blocking w.r.t. rover loop)."""
    logger.info(f"Dashboard starting on  http://0.0.0.0:{DASHBOARD_PORT}")
    app.run(host="0.0.0.0", port=DASHBOARD_PORT, debug=False, use_reloader=False)


def main():
    global _running

    # ── GPIO initialisation ───────────────────────────────────────────────────
    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)

    try:
        # ── Build hardware objects ────────────────────────────────────────────
        logger.info("Initialising sensors …")
        us_left, us_right, ir_left, ir_right, gyro = build_sensors()

        logger.info("Initialising motor controller …")
        motors = MotorController()
        motors.setup()

        # ── Start web dashboard ───────────────────────────────────────────────
        app = create_app(log_queue)
        dash_thread = threading.Thread(
            target=_start_dashboard, args=(app,), daemon=True
        )
        dash_thread.start()

        # ── Navigation loop ───────────────────────────────────────────────────
        navigator = Navigator(us_left, us_right, ir_left, ir_right, gyro, motors)
        logger.info("Rover navigation loop started. Dashboard: http://<rover-ip>:5000")

        while _running:
            state = navigator.run_step()
            time.sleep(LOOP_DELAY)

    finally:
        logger.info("Cleaning up GPIO …")
        try:
            motors.cleanup()
        except Exception:
            pass
        GPIO.cleanup()
        logger.info("Rover stopped cleanly.")


if __name__ == "__main__":
    main()
