#!/usr/bin/python3

import time
import atexit
import threading

import RPi.GPIO as GPIO
import cv2
from picamera2 import Picamera2
from ultralytics import YOLO
from flask import Flask, request, jsonify, Response


# ============================================================
# YOLO MODEL
# ============================================================

MODEL_PATH = "yolov8n.pt"
TARGET_LABEL = "bottle"

print("[INFO] Loading YOLO model...")
model = YOLO(MODEL_PATH)
print("[INFO] YOLO model loaded.")


# ============================================================
# GPIO / MOTOR SETUP
# ============================================================

# BCM pin numbers
LEFT_IN1  = 22
LEFT_IN2  = 23
RIGHT_IN3 = 17
RIGHT_IN4 = 27

ENA = 18
ENB = 19

FREQ_HZ = 1000
DEFAULT_SPEED = 50
MANUAL_MOVEMENT_TIME = 0.25

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

for pin in [LEFT_IN1, LEFT_IN2, RIGHT_IN3, RIGHT_IN4]:
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, GPIO.LOW)

for pin in [ENA, ENB]:
    GPIO.setup(pin, GPIO.OUT)

pwm1 = GPIO.PWM(ENA, FREQ_HZ)
pwm2 = GPIO.PWM(ENB, FREQ_HZ)

pwm1.start(DEFAULT_SPEED)
pwm2.start(DEFAULT_SPEED)

current_speed = DEFAULT_SPEED
motor_lock = threading.Lock()


# ============================================================
# MOTOR MOVEMENT FUNCTIONS
# ============================================================
# Direction has been inverted because forward/backward were reversed.
# GPIO pins stay the same. Only HIGH/LOW direction logic is corrected.
# ============================================================

def stop():
    GPIO.output(LEFT_IN1, GPIO.LOW)
    GPIO.output(LEFT_IN2, GPIO.LOW)
    GPIO.output(RIGHT_IN3, GPIO.LOW)
    GPIO.output(RIGHT_IN4, GPIO.LOW)


def forward():
    # Corrected forward direction
    GPIO.output(LEFT_IN1, GPIO.LOW)
    GPIO.output(LEFT_IN2, GPIO.HIGH)

    GPIO.output(RIGHT_IN3, GPIO.LOW)
    GPIO.output(RIGHT_IN4, GPIO.HIGH)


def backward():
    # Corrected backward direction
    GPIO.output(LEFT_IN1, GPIO.HIGH)
    GPIO.output(LEFT_IN2, GPIO.LOW)

    GPIO.output(RIGHT_IN3, GPIO.HIGH)
    GPIO.output(RIGHT_IN4, GPIO.LOW)


def turn_right():
    # Corrected pivot left:
    # left side backward, right side forward
    GPIO.output(LEFT_IN1, GPIO.HIGH)
    GPIO.output(LEFT_IN2, GPIO.LOW)

    GPIO.output(RIGHT_IN3, GPIO.LOW)
    GPIO.output(RIGHT_IN4, GPIO.HIGH)


def turn_left():
    # Corrected pivot right:
    # left side forward, right side backward
    GPIO.output(LEFT_IN1, GPIO.LOW)
    GPIO.output(LEFT_IN2, GPIO.HIGH)

    GPIO.output(RIGHT_IN3, GPIO.HIGH)
    GPIO.output(RIGHT_IN4, GPIO.LOW)


def set_speed(speed_percent: int):
    global current_speed

    speed_percent = max(0, min(100, int(speed_percent)))
    current_speed = speed_percent

    pwm1.ChangeDutyCycle(speed_percent)
    pwm2.ChangeDutyCycle(speed_percent)


def motor_step(action, speed, duration):
    """
    Runs one short motor action safely.
    action can be: forward, backward, left, right, stop
    """

    with motor_lock:
        set_speed(speed)

        if action == "forward":
            forward()

        elif action == "backward":
            backward()

        elif action == "left":
            turn_left()

        elif action == "right":
            turn_right()

        else:
            stop()
            return

        time.sleep(duration)
        stop()


# ============================================================
# CAMERA SETUP
# ============================================================

FRAME_W = 320
FRAME_H = 240

picam2 = Picamera2()

camera_config = picam2.create_video_configuration(
    main={
        "format": "YUV420",
        "size": (FRAME_W, FRAME_H)
    }
)

picam2.configure(camera_config)
picam2.start()

time.sleep(1)

print("[INFO] Camera started at 320x240 YUV420")


# ============================================================
# SHARED VISION / AUTONOMY STATE
# ============================================================

running = True

frame_lock = threading.Lock()
target_lock = threading.Lock()
auto_lock = threading.Lock()

latest_jpg = None

latest_target = {
    "found": False,
    "label": TARGET_LABEL,
    "conf": 0.0,
    "cx": None,
    "cy": None,
    "x1": None,
    "y1": None,
    "x2": None,
    "y2": None,
    "area_ratio": 0.0,
    "age": 999.0,
    "last_seen": 0.0
}

autonomous_enabled = False
autonomous_status = "Autonomous OFF"


# ============================================================
# AUTONOMOUS NAVIGATION PARAMETERS - GENTLE TEST VERSION
# ============================================================

CONF_THRESHOLD = 0.45

CENTER_TOLERANCE_PIXELS = 28
FORWARD_CENTER_LIMIT_PIXELS = 45

REACHED_AREA_RATIO = 0.20
TARGET_TIMEOUT = 0.8

AUTO_FORWARD_SPEED = 32
AUTO_TURN_SPEED = 30
AUTO_SEARCH_SPEED = 26
AUTO_ROLLBACK_SPEED = 28

AUTO_FORWARD_STEP = 0.07
AUTO_TURN_STEP = 0.045
AUTO_SEARCH_STEP = 0.045
AUTO_ROLLBACK_TURN_STEP = 0.04
AUTO_ROLLBACK_BACK_STEP = 0.06

VISION_SETTLE_TIME = 0.16
AUTO_DECISION_DELAY = 0.05

ERROR_WORSE_MARGIN = 12
SEARCH_STEPS_BEFORE_REVERSE = 12


# ============================================================
# VISION THREAD
# ============================================================

def vision_loop():
    global latest_jpg, latest_target, running

    print("[INFO] Vision thread started.")

    while running:
        try:
            with frame_lock:
                yuv = picam2.capture_array("main")

            frame_bgr = cv2.cvtColor(yuv, cv2.COLOR_YUV2BGR_I420)
            frame_bgr = frame_bgr[:, :FRAME_W]

            results = model(frame_bgr, verbose=False, imgsz=320)[0]

            best_bottle = None
            best_conf = 0.0

            for box in results.boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                cls_id = int(box.cls[0].item())
                conf = float(box.conf[0].item())
                label = model.names[cls_id]

                if conf < CONF_THRESHOLD:
                    continue

                x1i = int(x1)
                y1i = int(y1)
                x2i = int(x2)
                y2i = int(y2)

                if label == TARGET_LABEL:
                    color = (0, 255, 255)
                    thickness = 3

                    if conf > best_conf:
                        best_conf = conf
                        best_bottle = {
                            "found": True,
                            "label": label,
                            "conf": conf,
                            "cx": int((x1 + x2) / 2),
                            "cy": int((y1 + y2) / 2),
                            "x1": x1i,
                            "y1": y1i,
                            "x2": x2i,
                            "y2": y2i,
                            "area_ratio": ((x2 - x1) * (y2 - y1)) / (FRAME_W * FRAME_H),
                            "last_seen": time.time()
                        }

                else:
                    color = (0, 255, 0)
                    thickness = 1

                cv2.rectangle(
                    frame_bgr,
                    (x1i, y1i),
                    (x2i, y2i),
                    color,
                    thickness
                )

                text = f"{label} {conf:.2f}"

                cv2.putText(
                    frame_bgr,
                    text,
                    (x1i, max(15, y1i - 5)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.45,
                    color,
                    1,
                    cv2.LINE_AA
                )

            now = time.time()

            with target_lock:
                if best_bottle is not None:
                    latest_target = best_bottle

                else:
                    latest_target["found"] = False
                    latest_target["age"] = now - latest_target.get("last_seen", 0.0)

            with auto_lock:
                auto_state_text = "ON" if autonomous_enabled else "OFF"
                auto_status_text = autonomous_status

            cv2.line(
                frame_bgr,
                (FRAME_W // 2, 0),
                (FRAME_W // 2, FRAME_H),
                (255, 0, 0),
                1
            )

            with target_lock:
                target_copy = latest_target.copy()

            if target_copy.get("found"):
                cx = target_copy["cx"]
                cy = target_copy["cy"]

                cv2.circle(frame_bgr, (cx, cy), 5, (0, 0, 255), -1)

                info = (
                    f"BOTTLE conf={target_copy['conf']:.2f} "
                    f"area={target_copy['area_ratio']:.2f}"
                )

                cv2.putText(
                    frame_bgr,
                    info,
                    (5, 20),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.45,
                    (0, 255, 255),
                    1,
                    cv2.LINE_AA
                )

            else:
                cv2.putText(
                    frame_bgr,
                    "Bottle not detected",
                    (5, 20),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.45,
                    (0, 0, 255),
                    1,
                    cv2.LINE_AA
                )

            cv2.putText(
                frame_bgr,
                f"AUTO: {auto_state_text} | {auto_status_text}",
                (5, FRAME_H - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.45,
                (255, 255, 255),
                1,
                cv2.LINE_AA
            )

            ret, buffer = cv2.imencode(".jpg", frame_bgr)

            if ret:
                latest_jpg = buffer.tobytes()

        except Exception as e:
            print("[ERROR] Vision loop:", e)
            time.sleep(0.2)

    print("[INFO] Vision thread stopped.")


# ============================================================
# AUTONOMOUS BOTTLE NAVIGATION THREAD - GENTLE WITH ROLLBACK
# ============================================================

search_direction = "left"
search_step_count = 0


def set_auto_status(message):
    global autonomous_status

    with auto_lock:
        autonomous_status = message


def get_autonomous_enabled():
    with auto_lock:
        return autonomous_enabled


def set_autonomous_enabled(value: bool):
    global autonomous_enabled

    with auto_lock:
        autonomous_enabled = value


def opposite_action(action):
    if action == "left":
        return "right"

    if action == "right":
        return "left"

    if action == "forward":
        return "backward"

    if action == "backward":
        return "forward"

    return "stop"


def get_target_snapshot():
    with target_lock:
        target = latest_target.copy()

    now = time.time()
    last_seen = target.get("last_seen", 0.0)

    if last_seen:
        target["age"] = now - last_seen
    else:
        target["age"] = 999.0

    target["fresh"] = bool(target.get("found")) and target["age"] <= TARGET_TIMEOUT

    if target["fresh"] and target.get("cx") is not None:
        target["error_x"] = target["cx"] - (FRAME_W // 2)
    else:
        target["error_x"] = None

    return target


def wait_for_target_update():
    time.sleep(VISION_SETTLE_TIME)
    return get_target_snapshot()


def rollback_turn(previous_action):
    reverse_action = opposite_action(previous_action)

    set_auto_status(f"Rollback: undoing {previous_action} by turning {reverse_action}")

    motor_step(
        reverse_action,
        AUTO_ROLLBACK_SPEED,
        AUTO_ROLLBACK_TURN_STEP
    )

    time.sleep(VISION_SETTLE_TIME)


def rollback_forward():
    set_auto_status("Rollback: moving backward gently")

    motor_step(
        "backward",
        AUTO_ROLLBACK_SPEED,
        AUTO_ROLLBACK_BACK_STEP
    )

    time.sleep(VISION_SETTLE_TIME)


def cautious_turn(turn_action, before_target):
    before_error = before_target.get("error_x")

    if before_error is None:
        return False

    before_abs_error = abs(before_error)

    if turn_action == "left":
        set_auto_status("Bottle is left - gentle left adjustment")
    else:
        set_auto_status("Bottle is right - gentle right adjustment")

    motor_step(
        turn_action,
        AUTO_TURN_SPEED,
        AUTO_TURN_STEP
    )

    after_target = wait_for_target_update()

    if not after_target["fresh"]:
        set_auto_status(f"Lost bottle after turning {turn_action}")
        rollback_turn(turn_action)
        return False

    after_error = after_target.get("error_x")

    if after_error is None:
        rollback_turn(turn_action)
        return False

    after_abs_error = abs(after_error)

    if after_abs_error > before_abs_error + ERROR_WORSE_MARGIN:
        set_auto_status(
            f"Turn {turn_action} made alignment worse "
            f"({before_abs_error:.0f} -> {after_abs_error:.0f})"
        )

        rollback_turn(turn_action)
        return False

    set_auto_status(
        f"Turn {turn_action} accepted "
        f"({before_abs_error:.0f} -> {after_abs_error:.0f})"
    )

    return True


def cautious_forward(before_target):
    before_area = before_target.get("area_ratio", 0.0)

    set_auto_status("Bottle centered - moving forward gently")

    motor_step(
        "forward",
        AUTO_FORWARD_SPEED,
        AUTO_FORWARD_STEP
    )

    after_target = wait_for_target_update()

    if not after_target["fresh"]:
        set_auto_status("Lost bottle after moving forward")
        rollback_forward()
        return False

    after_error = after_target.get("error_x")

    if after_error is None:
        rollback_forward()
        return False

    if abs(after_error) > FORWARD_CENTER_LIMIT_PIXELS:
        set_auto_status("Bottle drifted away from center after forward move")
        rollback_forward()
        return False

    after_area = after_target.get("area_ratio", 0.0)

    if after_area + 0.02 < before_area:
        set_auto_status("Bottle became smaller after forward move - rollback")
        rollback_forward()
        return False

    set_auto_status("Forward step accepted")

    return True


def gentle_search_step():
    global search_direction, search_step_count

    set_auto_status(f"Searching gently - turning {search_direction}")

    motor_step(
        search_direction,
        AUTO_SEARCH_SPEED,
        AUTO_SEARCH_STEP
    )

    search_step_count += 1

    time.sleep(VISION_SETTLE_TIME)

    target = get_target_snapshot()

    if target["fresh"]:
        search_step_count = 0
        set_auto_status("Bottle found during search")
        return True

    if search_step_count >= SEARCH_STEPS_BEFORE_REVERSE:
        search_direction = opposite_action(search_direction)
        search_step_count = 0
        set_auto_status(f"Search direction changed to {search_direction}")

    return False


def autonomous_loop():
    global running

    print("[INFO] Autonomous thread started.")

    while running:
        if not get_autonomous_enabled():
            time.sleep(0.1)
            continue

        target = get_target_snapshot()

        if not target["fresh"]:
            gentle_search_step()
            time.sleep(AUTO_DECISION_DELAY)
            continue

        area_ratio = target["area_ratio"]
        error_x = target["error_x"]

        if area_ratio >= REACHED_AREA_RATIO:
            set_auto_status("Bottle reached - stopping")

            with motor_lock:
                stop()

            set_autonomous_enabled(False)
            time.sleep(0.2)
            continue

        if error_x is None:
            set_auto_status("Invalid target position - searching again")
            gentle_search_step()
            time.sleep(AUTO_DECISION_DELAY)
            continue

        if error_x > CENTER_TOLERANCE_PIXELS:
            cautious_turn("right", target)

        elif error_x < -CENTER_TOLERANCE_PIXELS:
            cautious_turn("left", target)

        else:
            cautious_forward(target)

        time.sleep(AUTO_DECISION_DELAY)

    print("[INFO] Autonomous thread stopped.")


# ============================================================
# FLASK APP
# ============================================================

app = Flask(__name__)


@app.route("/")
def index():
    html = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Pi Robot + YOLO Bottle Autonomous</title>

    <style>
        body {
            font-family: Arial, sans-serif;
            text-align: center;
            margin-top: 20px;
            background: #111;
            color: #eee;
        }

        h1, h2 {
            margin: 10px 0;
        }

        .video-container {
            margin-top: 20px;
            display: inline-block;
            background: #222;
            padding: 10px;
            border-radius: 10px;
        }

        img {
            border-radius: 8px;
        }

        .controls {
            display: inline-block;
            margin-top: 10px;
        }

        button {
            width: 130px;
            height: 50px;
            font-size: 16px;
            margin: 5px;
            border-radius: 8px;
            cursor: pointer;
        }

        .stop-btn {
            background: #aa2222;
            color: white;
        }

        .auto-btn {
            width: 220px;
            background: #444;
            color: white;
        }

        .auto-on {
            background: #009944;
            color: white;
        }

        .speed-control {
            margin-top: 20px;
        }

        input[type=range] {
            width: 300px;
        }

        input[type=number] {
            width: 70px;
        }

        #status, #autoStatus, #targetStatus {
            margin-top: 12px;
            font-weight: bold;
        }
    </style>
</head>

<body>
    <h1>Autonomous Robot</h1>

    <div class="video-container">
        <h2>Live Video 320x240</h2>
        <img id="video" src="/video_feed" width="320" height="240" />
    </div>

    <div class="controls">
        <div>
            <button onclick="sendMove('forward')">Forward</button>
        </div>

        <div>
            <button onclick="sendMove('left')">Left</button>
            <button class="stop-btn" onclick="sendMove('stop')">Stop</button>
            <button onclick="sendMove('right')">Right</button>
        </div>

        <div>
            <button onclick="sendMove('backward')">Backward</button>
        </div>

        <div>
            <button id="autoBtn" class="auto-btn" onclick="toggleAuto()">
                Autonomous Bottle: OFF
            </button>
        </div>
    </div>

    <div class="speed-control">
        <h2>Manual Speed</h2>

        <input type="range" id="speedSlider" min="0" max="100" value="50" oninput="sliderChanged(this.value)">

        <input type="number" id="speedText" min="0" max="100" value="50" onchange="textChanged(this.value)"> %

        <button onclick="applySpeed()">Set Speed</button>
    </div>

    <div id="status">Status: Idle</div>
    <div id="autoStatus">Autonomous: OFF</div>
    <div id="targetStatus">Target: Waiting</div>

    <script>
        function sendMove(direction) {
            fetch('/move', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({dir: direction})
            })
            .then(response => response.json())
            .then(data => {
                document.getElementById('status').innerText = 'Status: ' + data.message;
                refreshState();
            })
            .catch(err => {
                document.getElementById('status').innerText = 'Status: Error sending command';
                console.error(err);
            });
        }

        function toggleAuto() {
            fetch('/auto', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({toggle: true})
            })
            .then(response => response.json())
            .then(data => {
                document.getElementById('status').innerText = 'Status: ' + data.message;
                refreshState();
            })
            .catch(err => {
                document.getElementById('status').innerText = 'Status: Error toggling autonomous mode';
                console.error(err);
            });
        }

        function sliderChanged(value) {
            document.getElementById('speedText').value = value;
        }

        function textChanged(value) {
            if (value < 0) value = 0;
            if (value > 100) value = 100;

            document.getElementById('speedText').value = value;
            document.getElementById('speedSlider').value = value;
        }

        function applySpeed() {
            const value = parseInt(document.getElementById('speedText').value);

            fetch('/speed', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({speed: value})
            })
            .then(response => response.json())
            .then(data => {
                document.getElementById('status').innerText = 'Status: ' + data.message;
                refreshState();
            })
            .catch(err => {
                document.getElementById('status').innerText = 'Status: Error setting speed';
                console.error(err);
            });
        }

        function refreshState() {
            fetch('/state')
            .then(response => response.json())
            .then(data => {
                const autoBtn = document.getElementById('autoBtn');

                if (data.autonomous_enabled) {
                    autoBtn.innerText = 'Autonomous Bottle: ON';
                    autoBtn.classList.add('auto-on');
                } else {
                    autoBtn.innerText = 'Autonomous Bottle: OFF';
                    autoBtn.classList.remove('auto-on');
                }

                document.getElementById('autoStatus').innerText =
                    'Autonomous: ' + data.autonomous_status;

                if (data.target.found) {
                    document.getElementById('targetStatus').innerText =
                        'Target: bottle | conf=' + data.target.conf.toFixed(2) +
                        ' | cx=' + data.target.cx +
                        ' | area=' + data.target.area_ratio.toFixed(2) +
                        ' | error=' + data.target.error_x;
                } else {
                    document.getElementById('targetStatus').innerText =
                        'Target: bottle not detected';
                }
            })
            .catch(err => {
                console.error(err);
            });
        }

        setInterval(refreshState, 500);
        refreshState();
    </script>
</body>
</html>
    """

    return Response(html, mimetype="text/html")


# ============================================================
# VIDEO STREAM ROUTE
# ============================================================

def gen_frames():
    while True:
        if latest_jpg is None:
            time.sleep(0.05)
            continue

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n" +
            latest_jpg +
            b"\r\n"
        )

        time.sleep(0.03)


@app.route("/video_feed")
def video_feed():
    return Response(
        gen_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )


# ============================================================
# ROBOT CONTROL API
# ============================================================

@app.route("/move", methods=["POST"])
def move():
    data = request.get_json(force=True)
    direction = data.get("dir", "stop")

    set_autonomous_enabled(False)
    set_auto_status("Autonomous OFF - manual command used")

    if direction == "forward":
        motor_step("forward", current_speed, MANUAL_MOVEMENT_TIME)
        msg = "Moving forward"

    elif direction == "backward":
        motor_step("backward", current_speed, MANUAL_MOVEMENT_TIME)
        msg = "Moving backward"

    elif direction == "left":
        motor_step("left", current_speed, MANUAL_MOVEMENT_TIME)
        msg = "Turning left"

    elif direction == "right":
        motor_step("right", current_speed, MANUAL_MOVEMENT_TIME)
        msg = "Turning right"

    else:
        with motor_lock:
            stop()

        msg = "Stopped"

    return jsonify({"ok": True, "message": msg})


@app.route("/speed", methods=["POST"])
def speed():
    data = request.get_json(force=True)
    value = int(data.get("speed", DEFAULT_SPEED))

    set_speed(value)

    return jsonify({"ok": True, "message": f"Manual speed set to {value}%"})


@app.route("/auto", methods=["POST"])
def auto():
    current_state = get_autonomous_enabled()
    new_state = not current_state

    set_autonomous_enabled(new_state)

    if new_state:
        set_auto_status("Autonomous ON - searching gently for bottle")
        msg = "Autonomous bottle navigation started"

    else:
        set_auto_status("Autonomous OFF")

        with motor_lock:
            stop()

        msg = "Autonomous bottle navigation stopped"

    return jsonify({
        "ok": True,
        "autonomous_enabled": new_state,
        "message": msg
    })


@app.route("/state")
def state():
    target = get_target_snapshot()

    with auto_lock:
        auto_enabled = autonomous_enabled
        auto_status = autonomous_status

    return jsonify({
        "ok": True,
        "autonomous_enabled": auto_enabled,
        "autonomous_status": auto_status,
        "current_speed": current_speed,
        "target": target
    })


# ============================================================
# CLEANUP ON EXIT
# ============================================================

@atexit.register
def cleanup():
    global running

    print("[INFO] Cleaning up GPIO and camera...")

    running = False

    with motor_lock:
        stop()

    try:
        pwm1.stop()
        pwm2.stop()
    except Exception:
        pass

    try:
        picam2.stop()
        picam2.close()
    except Exception:
        pass

    try:
        GPIO.cleanup()
    except Exception:
        pass

    print("[INFO] Cleanup done.")


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    print("[INFO] Starting background vision thread...")
    vision_thread = threading.Thread(target=vision_loop, daemon=True)
    vision_thread.start()

    print("[INFO] Starting autonomous navigation thread...")
    auto_thread = threading.Thread(target=autonomous_loop, daemon=True)
    auto_thread.start()

    print("[INFO] Starting Flask server on 0.0.0.0:5000")
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=True)