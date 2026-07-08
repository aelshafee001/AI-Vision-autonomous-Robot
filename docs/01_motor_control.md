# Lab 01 Notes: Motor Control with Raspberry Pi GPIO

## Objective

Control the robot's motors using Raspberry Pi GPIO pins and an H-bridge motor driver.

## Motor Driver Concept

A DC motor needs more current than Raspberry Pi GPIO can provide. Therefore, the GPIO pins do not power the motor directly. Instead, they send control signals to a motor driver.

The motor driver receives:

- Direction control signals
- PWM enable signal
- Motor power from a battery
- Common ground with Raspberry Pi

## GPIO Pin Mapping

| Function | BCM GPIO |
|---|---:|
| Left motor IN1 | GPIO22 |
| Left motor IN2 | GPIO23 |
| Right motor IN3 | GPIO17 |
| Right motor IN4 | GPIO27 |
| Left PWM ENA | GPIO18 |
| Right PWM ENB | GPIO19 |

## Motion Logic

Forward and backward depend on motor wiring. If the robot moves backward when the code says forward, either swap motor wires or invert the software logic.

The final project uses corrected software logic:

- `forward()` drives both sides forward.
- `backward()` drives both sides backward.
- `turn_left()` pivots the robot left.
- `turn_right()` pivots the robot right.
- `stop()` turns all direction outputs LOW.

## PWM

PWM changes motor speed by changing duty cycle.

Example:

```python
pwm1.ChangeDutyCycle(50)
pwm2.ChangeDutyCycle(50)
```

This sets both motors to approximately 50% speed.

## Testing Tips

1. Lift robot wheels before testing.
2. Test one movement at a time.
3. Start with 30% to 50% speed.
4. Verify forward/backward first.
5. Verify left/right after forward/backward are correct.
6. Keep a physical switch for motor power.
