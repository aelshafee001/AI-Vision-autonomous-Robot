# Troubleshooting

## pip install ultralytics gives externally-managed-environment

Use a virtual environment:

```bash
python3 -m venv --system-site-packages lab05env
source lab05env/bin/activate
pip install ultralytics
```

Do not use `--break-system-packages` unless you fully understand the risk.

## No web page opens

Check that Flask is running:

```bash
python3 src/robot_lab05_autonomous_bottle.py
```

Check Raspberry Pi IP:

```bash
hostname -I
```

Open:

```text
http://IP_ADDRESS:5000
```

## Camera not detected

Run:

```bash
rpicam-hello --list-cameras
```

If no camera appears, power off and reconnect the camera cable.

## OpenCV missing

Install:

```bash
sudo apt install -y python3-opencv
```

## Picamera2 missing

Install:

```bash
sudo apt install -y python3-picamera2
```

## GPIO missing

Install:

```bash
sudo apt install -y python3-rpi-lgpio
```

## YOLO model missing

Run:

```bash
python3 - <<'PY'
from ultralytics import YOLO
model = YOLO('yolov8n.pt')
print('Model ready')
PY
```

## Robot moves backward when pressing forward

Invert both forward and backward logic in software or swap both motor polarities.

The final code already uses corrected direction logic based on the tested robot.

## Robot searches too fast

Reduce:

```python
AUTO_SEARCH_SPEED
AUTO_SEARCH_STEP
```

## Robot loses bottle while turning

Reduce:

```python
AUTO_TURN_STEP
```

Increase:

```python
VISION_SETTLE_TIME
```

## Robot moves forward too early

Reduce:

```python
CENTER_TOLERANCE_PIXELS
```

## Robot stops too far from bottle

Increase:

```python
REACHED_AREA_RATIO
```

## Robot gets too close to bottle

Decrease:

```python
REACHED_AREA_RATIO
```
