# Lab 04 Notes: YOLO Object Detection

## Objective

Run YOLOv8 object detection on the live camera stream.

## YOLO Model

The project uses:

```python
MODEL_PATH = "yolov8n.pt"
model = YOLO(MODEL_PATH)
```

`yolov8n.pt` is the nano model. It is small and suitable for Raspberry Pi testing.

## Detection Output

YOLO returns bounding boxes. Each detection includes:

- Bounding box coordinates
- Class ID
- Confidence score
- Class label

Example fields:

```python
x1, y1, x2, y2 = box.xyxy[0].tolist()
cls_id = int(box.cls[0].item())
conf = float(box.conf[0].item())
label = model.names[cls_id]
```

## Bottle Filtering

The final project focuses on:

```python
TARGET_LABEL = "bottle"
```

Only bottle detections are used for autonomous navigation.

## Best Target Selection

If YOLO detects multiple bottles, the code chooses the detection with highest confidence.

## Target Data

The robot stores:

- `cx`: bottle center x-coordinate
- `cy`: bottle center y-coordinate
- `area_ratio`: bounding box area relative to image size
- `conf`: detection confidence
- `last_seen`: time of latest detection

## Visualization

The stream draws:

- Bounding box
- Label and confidence
- Screen center line
- Target center dot
- Autonomous status text
