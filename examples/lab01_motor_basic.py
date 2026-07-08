#!/usr/bin/python3
"""
Lab 01: Basic Raspberry Pi motor control.

Purpose:
- Test GPIO wiring.
- Test forward/backward/left/right/stop.
- Test PWM speed control.

Run:
    python3 examples/lab01_motor_basic.py
"""

import time
import RPi.GPIO as GPIO

LEFT_IN1 = 22
LEFT_IN2 = 23
RIGHT_IN3 = 17
RIGHT_IN4 = 27
ENA = 18
ENB = 19

FREQ_HZ = 1000
DEFAULT_SPEED = 50

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

for pin in [LEFT_IN1, LEFT_IN2, RIGHT_IN3, RIGHT_IN4, ENA, ENB]:
    GPIO.setup(pin, GPIO.OUT)

pwm_left = GPIO.PWM(ENA, FREQ_HZ)
pwm_right = GPIO.PWM(ENB, FREQ_HZ)
pwm_left.start(DEFAULT_SPEED)
pwm_right.start(DEFAULT_SPEED)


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


try:
    print("Forward")
    forward()
    time.sleep(1)
    stop()
    time.sleep(0.5)

    print("Backward")
    backward()
    time.sleep(1)
    stop()
    time.sleep(0.5)

    print("Left")
    turn_left()
    time.sleep(0.5)
    stop()
    time.sleep(0.5)

    print("Right")
    turn_right()
    time.sleep(0.5)
    stop()

finally:
    stop()
    pwm_left.stop()
    pwm_right.stop()
    GPIO.cleanup()
    print("Cleanup done")
