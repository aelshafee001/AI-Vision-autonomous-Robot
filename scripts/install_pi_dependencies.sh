#!/usr/bin/env bash
set -e

sudo apt update
sudo apt install -y python3-full python3-pip python3-venv
sudo apt install -y python3-rpi-lgpio python3-picamera2 python3-opencv

python3 -m venv --system-site-packages lab05env
source lab05env/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

python3 - <<'PY'
from ultralytics import YOLO
model = YOLO('yolov8n.pt')
print('YOLOv8n model is ready.')
PY

echo "Installation completed. Run: source lab05env/bin/activate && python3 src/robot_lab05_autonomous_bottle.py"
