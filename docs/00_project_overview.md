# Project Overview

This project demonstrates a complete robotics stack on Raspberry Pi 5.

The project evolves through five labs:

1. **Lab 01: Motor Control**  
   Learn how to control DC motors through GPIO and PWM.

2. **Lab 02: Web Control**  
   Add a Flask web interface to send movement commands from a browser.

3. **Lab 03: Camera Streaming**  
   Add Picamera2 and stream live video to the browser.

4. **Lab 04: YOLO Detection**  
   Add Ultralytics YOLOv8 to detect objects in the live camera stream.

5. **Lab 05: Autonomous Bottle Navigation**  
   Add autonomous behavior: search for a bottle, center it, move toward it, and rollback bad movements.

## Final Robot Behavior

The final robot has two modes:

- **Manual mode**: the user controls the robot from a browser.
- **Autonomous mode**: the robot detects a bottle and moves toward it gently.

## Main Concepts

- GPIO digital output
- PWM speed control
- H-bridge motor direction control
- Flask routes and JSON APIs
- MJPEG video streaming
- Camera frame conversion
- YOLO object detection
- Bounding box center calculation
- Approximate distance estimation using bounding box area
- Multithreading
- Locks for safe shared state
- Rollback after bad movement
