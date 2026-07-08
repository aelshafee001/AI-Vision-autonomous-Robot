# Wiring Guide

## GPIO Numbering

Use BCM numbering in the Python code.

## Motor Driver Wiring

| Raspberry Pi | Motor Driver |
|---|---|
| GPIO22 | IN1 |
| GPIO23 | IN2 |
| GPIO17 | IN3 |
| GPIO27 | IN4 |
| GPIO18 | ENA |
| GPIO19 | ENB |
| GND | GND |

## Motor Power

Do not power the motors from Raspberry Pi 5V.

Use a separate motor battery connected to the motor driver power input.

## Common Ground

Connect Raspberry Pi GND to motor driver GND.

Without common ground, GPIO signals may not be interpreted correctly.

## Camera Connection

1. Shut down Raspberry Pi.
2. Disconnect power.
3. Connect the camera ribbon cable.
4. Check cable orientation.
5. Reconnect power.
6. Test with:

```bash
rpicam-hello --list-cameras
```

## Direction Problems

If both forward and backward are reversed, invert the HIGH/LOW logic in software or swap motor wires on both sides.

If only one side is reversed, swap that side's motor wires or invert that side's logic only.
