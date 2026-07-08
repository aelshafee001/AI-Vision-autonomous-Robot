#!/usr/bin/python3
"""
Lab 02: Web-controlled robot movement using Flask.

Run:
    python3 examples/lab02_web_motor_control.py
Open:
    http://RASPBERRY_PI_IP:5000
"""

import time
import atexit
import RPi.GPIO as GPIO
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

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

for pin in [LEFT_IN1, LEFT_IN2, RIGHT_IN3, RIGHT_IN4, ENA, ENB]:
    GPIO.setup(pin, GPIO.OUT)

pwm1 = GPIO.PWM(ENA, FREQ_HZ)
pwm2 = GPIO.PWM(ENB, FREQ_HZ)
pwm1.start(DEFAULT_SPEED)
pwm2.start(DEFAULT_SPEED)
current_speed = DEFAULT_SPEED


def stop():
    GPIO.output(LEFT_IN1, GPIO.LOW)
    GPIO.output(LEFT_IN2, GPIO.LOW)
    GPIO.output(RIGHT_IN3, GPIO.LOW)
    GPIO.output(RIGHT_IN4, GPIO.LOW)


def forward():
    GPIO.output(LEFT_IN1, GPIO.LOW)
    GPIO.output(LEFT_IN2, GPIO.HIGH)
    GPIO.output(RIGHT_IN3, GPIO.LOW)
    GPIO.output(RIGHT_IN4, GPIO.HIGH)


def backward():
    GPIO.output(LEFT_IN1, GPIO.HIGH)
    GPIO.output(LEFT_IN2, GPIO.LOW)
    GPIO.output(RIGHT_IN3, GPIO.HIGH)
    GPIO.output(RIGHT_IN4, GPIO.LOW)


def turn_left():
    GPIO.output(LEFT_IN1, GPIO.LOW)
    GPIO.output(LEFT_IN2, GPIO.HIGH)
    GPIO.output(RIGHT_IN3, GPIO.HIGH)
    GPIO.output(RIGHT_IN4, GPIO.LOW)


def turn_right():
    GPIO.output(LEFT_IN1, GPIO.HIGH)
    GPIO.output(LEFT_IN2, GPIO.LOW)
    GPIO.output(RIGHT_IN3, GPIO.LOW)
    GPIO.output(RIGHT_IN4, GPIO.HIGH)


def set_speed(value):
    global current_speed
    current_speed = max(0, min(100, int(value)))
    pwm1.ChangeDutyCycle(current_speed)
    pwm2.ChangeDutyCycle(current_speed)


app = Flask(__name__)


@app.route("/")
def index():
    html = """
<!DOCTYPE html>
<html>
<head><title>Lab 02 Robot Control</title></head>
<body style="font-family:Arial;text-align:center;">
<h1>Lab 02: Web Robot Control</h1>
<button onclick="move('forward')">Forward</button><br>
<button onclick="move('left')">Left</button>
<button onclick="move('stop')">Stop</button>
<button onclick="move('right')">Right</button><br>
<button onclick="move('backward')">Backward</button><br><br>
<input id="speed" type="range" min="0" max="100" value="50">
<button onclick="setSpeed()">Set Speed</button>
<div id="status">Status: Idle</div>
<script>
function move(d){fetch('/move',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({dir:d})}).then(r=>r.json()).then(d=>status.innerText=d.message);}
function setSpeed(){fetch('/speed',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({speed:speed.value})}).then(r=>r.json()).then(d=>status.innerText=d.message);}
</script>
</body></html>
"""
    return Response(html, mimetype="text/html")


@app.route("/move", methods=["POST"])
def move():
    direction = request.get_json(force=True).get("dir", "stop")
    if direction == "forward":
        forward(); msg = "Moving forward"
    elif direction == "backward":
        backward(); msg = "Moving backward"
    elif direction == "left":
        turn_left(); msg = "Turning left"
    elif direction == "right":
        turn_right(); msg = "Turning right"
    else:
        stop(); msg = "Stopped"
    if direction != "stop":
        time.sleep(MOVEMENT_TIME)
        stop()
        msg += " step"
    return jsonify({"ok": True, "message": msg})


@app.route("/speed", methods=["POST"])
def speed():
    value = request.get_json(force=True).get("speed", DEFAULT_SPEED)
    set_speed(value)
    return jsonify({"ok": True, "message": f"Speed set to {current_speed}%"})


@atexit.register
def cleanup():
    stop(); pwm1.stop(); pwm2.stop(); GPIO.cleanup()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
