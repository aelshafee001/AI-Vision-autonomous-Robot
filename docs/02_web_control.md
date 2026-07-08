# Lab 02 Notes: Flask Web Control

## Objective

Control the robot from a web browser using Flask.

## Why Use Flask?

Flask is lightweight and simple. It can run directly on the Raspberry Pi and serve a control page to any browser on the same network.

## Main Routes

| Route | Method | Purpose |
|---|---|---|
| `/` | GET | Shows the control page |
| `/move` | POST | Sends movement command |
| `/speed` | POST | Updates motor PWM speed |

## JSON Movement Command

The browser sends:

```json
{"dir": "forward"}
```

Other possible values:

```text
forward
backward
left
right
stop
```

## Discrete Motion

The robot moves in short steps:

```text
move
wait 0.25 seconds
stop
```

This is safer than continuous motion and easier to control remotely.

## Browser JavaScript

The browser uses `fetch()` to send commands:

```javascript
fetch('/move', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({dir: 'forward'})
})
```

## Network Access

Run Flask with:

```python
app.run(host='0.0.0.0', port=5000)
```

This makes the server accessible from other devices on the same network.
