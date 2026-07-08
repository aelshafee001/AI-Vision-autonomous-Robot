# Autonomous Raspberry Pi Robot with YOLOv8 Bottle Detection

A complete practical robotics project that evolves step by step from basic Raspberry Pi GPIO motor control to a web-controlled AI vision robot that detects a **bottle**, centers it in the camera view, moves toward it gently, and rolls back if a movement loses the target.

This repository is designed as a teaching package for a Raspberry Pi 5 robotics lab.

## Demo Video

The GitHub-friendly compressed demo video is included here:

```text
media/autonomousRobot01_github_under25MB.mp4
```

Original demo was compressed to stay under GitHub's 25 MB upload-friendly limit.

## Main Features

- Raspberry Pi 5 robot control using Python
- GPIO motor control through an H-bridge motor driver
- PWM speed control
- Flask web dashboard
- Browser-based manual movement controls
- Live Picamera2 camera streaming
- OpenCV frame conversion and annotation
- YOLOv8 object detection using Ultralytics
- Autonomous bottle tracking
- Gentle left/right correction
- Gentle forward approach
- Rollback if target is lost or alignment becomes worse
- Threaded design: vision, autonomous control, and Flask web server

## Repository Structure

```text
Autonomous-RaspberryPi-YOLO-Robot/
├── README.md
├── requirements.txt
├── .gitignore
├── LICENSE
├── src/
│   └── robot_lab05_autonomous_bottle.py
├── examples/
│   ├── lab01_motor_basic.py
│   ├── lab02_web_motor_control.py
│   ├── lab03_web_camera_stream.py
│   └── lab04_yolo_detection_web.py
├── docs/
│   ├── 00_project_overview.md
│   ├── 01_motor_control.md
│   ├── 02_web_control.md
│   ├── 03_camera_streaming.md
│   ├── 04_yolo_detection.md
│   ├── 05_autonomous_navigation.md
│   ├── wiring_guide.md
│   ├── technical_tips.md
│   ├── troubleshooting.md
│   └── youtube_description.md
├── scripts/
│   ├── install_pi_dependencies.sh
│   └── run_lab05.sh
└── media/
    └── autonomousRobot01_github_under25MB.mp4
```

## Hardware Required

| Component | Quantity | Notes |
|---|---:|---|
| Raspberry Pi 5 | 1 | Main controller |
| Raspberry Pi camera | 1 | Vision input |
| Robot chassis | 1 | 2-wheel or 4-wheel differential robot |
| DC motors | 2 or 4 | Left/right motor sides |
| H-bridge driver | 1 | L298N, TB6612FNG, or similar |
| Motor battery | 1 | Separate motor power recommended |
| Raspberry Pi power supply | 1 | Official supply recommended |
| Jumper wires | Several | GPIO and motor driver wiring |
| Bottle | 1 | Target object for autonomous navigation |

## GPIO Pin Mapping

The final code uses BCM numbering.

| Function | BCM GPIO | Typical Physical Pin |
|---|---:|---:|
| Left IN1 | GPIO22 | 15 |
| Left IN2 | GPIO23 | 16 |
| Right IN3 | GPIO17 | 11 |
| Right IN4 | GPIO27 | 13 |
| ENA PWM | GPIO18 | 12 |
| ENB PWM | GPIO19 | 35 |
| GND | GND | Any GND |

Important: Raspberry Pi GND and motor driver GND must be connected together.

## Quick Start on Raspberry Pi

```bash
sudo apt update
sudo apt install -y python3-full python3-pip python3-venv
sudo apt install -y python3-rpi-lgpio python3-picamera2 python3-opencv
```

Create and activate a virtual environment:

```bash
cd ~/Autonomous-RaspberryPi-YOLO-Robot
python3 -m venv --system-site-packages lab05env
source lab05env/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

Download/check YOLOv8 nano model:

```bash
python3 - <<'PY'
from ultralytics import YOLO
model = YOLO('yolov8n.pt')
print('YOLOv8n is ready')
PY
```

Run the final project:

```bash
python3 src/robot_lab05_autonomous_bottle.py
```

Open the robot dashboard:

```text
http://RASPBERRY_PI_IP:5000
```

Find the Raspberry Pi IP:

```bash
hostname -I
```

## Safe Testing Procedure

1. Put the robot on a stand so wheels are lifted.
2. Start the Python program.
3. Open the web dashboard.
4. Test manual Forward, Backward, Left, Right, Stop.
5. Verify the camera stream appears.
6. Place a bottle in front of the camera.
7. Verify YOLO detects the bottle.
8. Press Autonomous Bottle.
9. Observe the wheel behavior while still lifted.
10. Only then test on the floor at low speed.

## Main File

The final integrated file is:

```text
src/robot_lab05_autonomous_bottle.py
```

## Tuning Parameters

Inside the final code, tune these values carefully:

```python
AUTO_FORWARD_SPEED = 32
AUTO_TURN_SPEED = 30
AUTO_SEARCH_SPEED = 26
AUTO_ROLLBACK_SPEED = 28

AUTO_FORWARD_STEP = 0.07
AUTO_TURN_STEP = 0.045
AUTO_SEARCH_STEP = 0.045

CENTER_TOLERANCE_PIXELS = 28
REACHED_AREA_RATIO = 0.20
```

If the robot is too weak, increase speed slightly. If it overshoots, decrease step duration.

## Safety Notes

- Do not expose Flask port 5000 to the internet.
- Use only on a trusted local network.
- Keep a physical motor power switch available.
- Always test first with wheels lifted.
- Do not power motors directly from Raspberry Pi GPIO pins.
- Use common ground between Raspberry Pi and motor driver.

## Suggested YouTube Title

**Autonomous Raspberry Pi Robot with YOLOv8 Bottle Detection and Web Control**

## License

MIT License. See `LICENSE`.
