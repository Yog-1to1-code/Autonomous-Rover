# =============================================================================
# config.py – GPIO Pin Mappings & Constants
# Rover: Raspberry Pi 4B | BTS7960 Motor Drivers | Tank-drive (Left/Right)
# =============================================================================

# ── Ultrasonic Sensors (HC-SR04) ─────────────────────────────────────────────
TRIG_LEFT  = 23   # BCM GPIO – Left ultrasonic TRIG
ECHO_LEFT  = 24   # BCM GPIO – Left ultrasonic ECHO
TRIG_RIGHT = 27   # BCM GPIO – Right ultrasonic TRIG
ECHO_RIGHT = 22   # BCM GPIO – Right ultrasonic ECHO

# ── IR Sensors (downward-facing, pothole detection) ──────────────────────────
# LOW  = surface detected (normal)
# HIGH = no surface detected (pothole / drop)
IR_LEFT  = 17   # BCM GPIO – Left IR sensor
IR_RIGHT = 18   # BCM GPIO – Right IR sensor

# ── Motor Driver (BTS7960 ×2) ────────────────────────────────────────────────
# Left BTS7960 Module (controls front-left & rear-left motors)
L_EN_L  = 5    # BCM GPIO – Left side Enable (tie L_EN & R_EN together here)
R_PWM_L = 12   # BCM GPIO – Left side Forward PWM (RPWM)
L_PWM_L = 13   # BCM GPIO – Left side Reverse PWM (LPWM)

# Right BTS7960 Module (controls front-right & rear-right motors)
L_EN_R  = 6    # BCM GPIO – Right side Enable (tie L_EN & R_EN together here)
R_PWM_R = 19   # BCM GPIO – Right side Forward PWM (RPWM)
L_PWM_R = 26   # BCM GPIO – Right side Reverse PWM (LPWM)

# ── MPU-6050 ─────────────────────────────────────────────────────────────────
MPU6050_ADDR    = 0x68   # Default I2C address (AD0 low)
I2C_BUS         = 1      # I2C bus number on RPi 4B

# ── Behaviour Constants ───────────────────────────────────────────────────────
OBSTACLE_DIST_CM   = 25    # cm – trigger evasion if obstacle within this range
ULTRASONIC_TIMEOUT = 0.03  # s  – max pulse wait (caps at ~5 m range)
REVERSE_DURATION   = 0.6   # s  – how long to reverse before rotating
ROTATE_DEGREES     = 45    # degrees – how far to rotate when evading
MOTOR_SPEED        = 70    # % duty cycle for PWM (0–100)
LOOP_DELAY         = 0.05  # s  – main loop sleep between iterations

# ── Dashboard ────────────────────────────────────────────────────────────────
DASHBOARD_PORT     = 5000
LOG_BUFFER_SIZE    = 200   # max log lines kept in memory deque
