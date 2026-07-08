# Lab 05 Notes: Autonomous Bottle Navigation

## Objective

Make the robot autonomously navigate toward a bottle using YOLO detection.

## Navigation Logic

The robot follows this loop:

```text
Read latest bottle detection
    ↓
Bottle visible?
    ├── No → search gently
    └── Yes
          ↓
    Bottle centered?
          ├── No → turn left/right gently
          └── Yes → move forward gently
                    ↓
              Bottle close enough?
                    ├── No → repeat
                    └── Yes → stop
```

## Search Behavior

When the bottle is missing, the robot performs very small turns. After several failed search steps, it reverses direction. This avoids aggressive spinning.

## Centering Behavior

The robot calculates:

```python
error_x = bottle_cx - screen_center_x
```

Interpretation:

| error_x | Meaning | Action |
|---:|---|---|
| Positive | Bottle is right | Turn right |
| Negative | Bottle is left | Turn left |
| Near zero | Bottle centered | Move forward |

## Gentle Motion

The robot does not continuously drive. It performs short movement steps:

```text
move a little
stop
wait for vision update
make next decision
```

## Rollback Behavior

Rollback improves stability.

The robot rolls back if:

- A turn causes the bottle to disappear.
- A turn makes the center error worse.
- Moving forward causes the bottle to disappear.
- Moving forward causes the bottle to drift too far from center.
- Moving forward makes the bottle appear smaller.

## Stopping Condition

Since no distance sensor is used, the robot estimates distance using bounding box area:

```python
if area_ratio >= REACHED_AREA_RATIO:
    stop()
```

A larger object in the frame usually means the robot is closer.

## Important Tuning Values

```python
CENTER_TOLERANCE_PIXELS = 28
REACHED_AREA_RATIO = 0.20
AUTO_FORWARD_SPEED = 32
AUTO_TURN_SPEED = 30
AUTO_SEARCH_SPEED = 26
AUTO_FORWARD_STEP = 0.07
AUTO_TURN_STEP = 0.045
AUTO_SEARCH_STEP = 0.045
```

Start gently and increase slowly.
