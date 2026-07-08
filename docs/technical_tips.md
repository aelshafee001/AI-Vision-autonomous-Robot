# Technical Tips

## 1. Use a Virtual Environment

Recent Raspberry Pi OS versions may block global pip installs because system Python is externally managed.

Use:

```bash
python3 -m venv --system-site-packages lab05env
source lab05env/bin/activate
pip install flask ultralytics
```

The `--system-site-packages` option is important because Picamera2, OpenCV, and GPIO packages are installed through `apt`.

## 2. Keep YOLO Model Small

Use `yolov8n.pt` first. Larger models are slower on Raspberry Pi.

## 3. Use Low Resolution

Start with 320x240.

Higher resolution improves detection quality but reduces speed.

## 4. Test in Stages

Recommended order:

1. GPIO motor test
2. Flask movement test
3. Camera stream test
4. YOLO stream test
5. Autonomous mode with wheels lifted
6. Autonomous mode on floor

## 5. Tune Motion Gradually

If the robot overshoots:

```python
AUTO_TURN_STEP = 0.03
AUTO_FORWARD_STEP = 0.05
```

If the robot barely moves:

```python
AUTO_TURN_SPEED = 35
AUTO_FORWARD_SPEED = 38
```

## 6. Avoid Multiple Video Clients

Each browser connection to `/video_feed` adds load.

Use one browser while testing.

## 7. Use Physical Safety Controls

Keep a battery switch or motor power disconnect available.
