# Lab 03 Notes: Camera Streaming with Picamera2 and OpenCV

## Objective

Add live camera streaming to the robot web interface.

## Camera Pipeline

```text
Picamera2 capture
    ↓
YUV420 frame
    ↓
OpenCV BGR conversion
    ↓
JPEG encoding
    ↓
Flask MJPEG response
    ↓
Browser image tag
```

## Camera Resolution

The project uses:

```python
FRAME_W = 320
FRAME_H = 240
```

This keeps processing lightweight and suitable for Raspberry Pi.

## Color Conversion

The camera is configured as YUV420:

```python
"format": "YUV420"
```

OpenCV converts it to BGR:

```python
frame_bgr = cv2.cvtColor(yuv, cv2.COLOR_YUV2BGR_I420)
```

## MJPEG Streaming

The video is streamed as repeated JPEG frames:

```python
yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + jpg_bytes + b"\r\n"
```

The browser displays the stream using:

```html
<img src="/video_feed" width="320" height="240">
```

## Tips

- Use a low resolution for smoother streaming.
- Use one browser client while testing.
- If the video is delayed, reduce resolution or YOLO frequency.
- If colors are wrong, check the color conversion mode.
