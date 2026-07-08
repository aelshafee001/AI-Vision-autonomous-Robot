#!/usr/bin/python3
"""
Lab 03: Web robot control with live camera stream.

Run:
    python3 examples/lab03_web_camera_stream.py
Open:
    http://RASPBERRY_PI_IP:5000
"""

import time
import atexit
import threading
import RPi.GPIO as GPIO
import cv2
from picamera2 import Picamera2
from flask import Flask, request, jsonify, Response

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
current_speed = DEFAULT_SPEED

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


def set_speed(value):
    global current_speed
    current_speed = max(0, min(100, int(value)))
    pwm1.ChangeDutyCycle(current_speed); pwm2.ChangeDutyCycle(current_speed)


def gen_frames():
    while True:
        with frame_lock:
            yuv = picam2.capture_array("main")
        frame = cv2.cvtColor(yuv, cv2.COLOR_YUV2BGR_I420)
        frame = frame[:, :FRAME_W]
        ret, buffer = cv2.imencode(".jpg", frame)
        if not ret:
            continue
        yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + buffer.tobytes() + b"\r\n"


@app.route("/")
def index():
    return Response("""
<!DOCTYPE html><html><body style="font-family:Arial;text-align:center;">
<h1>Lab 03: Robot + Camera Stream</h1>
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
