#!/usr/bin/python3
"""
Lab 04: Web robot control with live YOLOv8 detection stream.

Run:
    python3 examples/lab04_yolo_detection_web.py
Open:
    http://RASPBERRY_PI_IP:5000
"""

import time
import atexit
import threading
import RPi.GPIO as GPIO
import cv2
from picamera2 import Picamera2
from ultralytics import YOLO
from flask import Flask, request, jsonify, Response

MODEL_PATH = "yolov8n.pt"
model = YOLO(MODEL_PATH)

LEFT_IN1 = 22
LEFT_IN2 = 23
RIGHT_IN3 = 17
RIGHT_IN4 = 27
ENA = 18
ENB = 19
FREQ_HZ = 1000
DEFAULT_SPEED = 50
MOVEMENT_TIME = 0.25
FRAME_W = 320
FRAME_H = 240

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)
for pin in [LEFT_IN1, LEFT_IN2, RIGHT_IN3, RIGHT_IN4, ENA, ENB]:
    GPIO.setup(pin, GPIO.OUT)

pwm1 = GPIO.PWM(ENA, FREQ_HZ)
pwm2 = GPIO.PWM(ENB, FREQ_HZ)
pwm1.start(DEFAULT_SPEED)
pwm2.start(DEFAULT_SPEED)

picam2 = Picamera2()
picam2.configure(picam2.create_video_configuration(main={"format": "YUV420", "size": (FRAME_W, FRAME_H)}))
picam2.start()
time.sleep(1)
frame_lock = threading.Lock()
app = Flask(__name__)


def stop():
    GPIO.output(LEFT_IN1, GPIO.LOW); GPIO.output(LEFT_IN2, GPIO.LOW)
    GPIO.output(RIGHT_IN3, GPIO.LOW); GPIO.output(RIGHT_IN4, GPIO.LOW)


def forward():
    GPIO.output(LEFT_IN1, GPIO.LOW); GPIO.output(LEFT_IN2, GPIO.HIGH)
    GPIO.output(RIGHT_IN3, GPIO.LOW); GPIO.output(RIGHT_IN4, GPIO.HIGH)


def backward():
    GPIO.output(LEFT_IN1, GPIO.HIGH); GPIO.output(LEFT_IN2, GPIO.LOW)
    GPIO.output(RIGHT_IN3, GPIO.HIGH); GPIO.output(RIGHT_IN4, GPIO.LOW)


def turn_left():
    GPIO.output(LEFT_IN1, GPIO.LOW); GPIO.output(LEFT_IN2, GPIO.HIGH)
    GPIO.output(RIGHT_IN3, GPIO.HIGH); GPIO.output(RIGHT_IN4, GPIO.LOW)


def turn_right():
    GPIO.output(LEFT_IN1, GPIO.HIGH); GPIO.output(LEFT_IN2, GPIO.LOW)
    GPIO.output(RIGHT_IN3, GPIO.LOW); GPIO.output(RIGHT_IN4, GPIO.HIGH)


def gen_frames():
    while True:
        with frame_lock:
            yuv = picam2.capture_array("main")
        frame = cv2.cvtColor(yuv, cv2.COLOR_YUV2BGR_I420)
        frame = frame[:, :FRAME_W]
        results = model(frame, verbose=False, imgsz=320)[0]
        for box in results.boxes:
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            cls_id = int(box.cls[0].item())
            conf = float(box.conf[0].item())
            label = model.names[cls_id]
            x1, y1, x2, y2 = map(int, [x1, y1, x2, y2])
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, f"{label} {conf:.2f}", (x1, max(15, y1 - 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)
        ret, buffer = cv2.imencode(".jpg", frame)
        if ret:
            yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + buffer.tobytes() + b"\r\n"


@app.route("/")
def index():
    return Response("""
<!DOCTYPE html><html><body style="font-family:Arial;text-align:center;">
<h1>Lab 04: Robot + YOLO Stream</h1>
<img src="/video_feed" width="320" height="240"><br>
<button onclick="move('forward')">Forward</button><br>
<button onclick="move('left')">Left</button><button onclick="move('stop')">Stop</button><button onclick="move('right')">Right</button><br>
<button onclick="move('backward')">Backward</button><br>
<script>
function move(d){fetch('/move',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({dir:d})});}
</script></body></html>
""", mimetype="text/html")


@app.route("/video_feed")
def video_feed():
    return Response(gen_frames(), mimetype="multipart/x-mixed-replace; boundary=frame")


@app.route("/move", methods=["POST"])
def move():
    direction = request.get_json(force=True).get("dir", "stop")
    if direction == "forward": forward()
    elif direction == "backward": backward()
    elif direction == "left": turn_left()
    elif direction == "right": turn_right()
    else: stop()
    if direction != "stop":
        time.sleep(MOVEMENT_TIME); stop()
    return jsonify({"ok": True})


@atexit.register
def cleanup():
    stop(); pwm1.stop(); pwm2.stop(); picam2.stop(); picam2.close(); GPIO.cleanup()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=True)
