
# Step 7 — Vehicle Movement and Manual Control

## 1. Movement Implementation

The `Car.move()` method implements the vehicle's movement using its current position, heading, speed, and steering command.

The movement process consists of five operations:

1. **Steering clamping:** Restricts the steering command to the range `[-1.0, 1.0]`.
2. **Heading update:** Changes the vehicle's heading according to the steering command and `TURN_RATE`.
3. **Radian conversion:** Converts the updated heading from degrees to radians.
4. **Horizontal movement:** Updates the X-coordinate using the cosine of the heading.
5. **Vertical movement:** Updates the Y-coordinate using the sine of the heading.

The mathematical model is:

$$
\theta_{t+1}=\theta_t+u_t\omega
$$

$$
x_{t+1}=x_t+v_t\cos(\theta_{t+1})
$$

$$
y_{t+1}=y_t+v_t\sin(\theta_{t+1})
$$

Where $u_t$ is the clamped steering command, $\omega$ is the turn rate, and $v_t$ is the vehicle's speed in pixels per frame. The heading is converted to radians before the trigonometric calculations.

The vehicle first updates its heading and then moves forward along the new direction. The implementation represents a simplified discrete-time vehicle movement model.

## 2. Speed Control

Manual speed control was implemented using keyboard input:

- **Up arrow:** Increases speed by `0.5` pixels/frame.
- **Down arrow:** Decreases speed by `0.5` pixels/frame.
- **Minimum speed:** Restricted to `0.0` using `max()`, preventing negative speed.

Speed and steering are controlled independently. Steering determines the vehicle's direction, while speed determines the distance traveled during each frame.

## 3. Speed Experiment

The vehicle was manually driven for three laps at speeds of 2 and 4 pixels/frame, with `TURN_RATE = 4.0`.

| Speed | Frames Off Line |
|---|---|
| 2 pixels/frame | Approximately 170–250 |
| 4 pixels/frame | Approximately 400–550 |

At the default speed of 2 pixels/frame, the vehicle was easier to control and maintain near the track line. Increasing the speed to 4 pixels/frame made accurate steering more difficult and resulted in substantially more frames off the line.

At higher speeds, the vehicle covers more distance between steering updates, while the maximum angular change per frame remains unchanged. Consequently, maintaining the intended trajectory requires more careful and earlier steering corrections.

## 4. Turn-Rate Experiment

The vehicle was tested at two different turn rates while maintaining a speed of 2 pixels/frame.

| Turn Rate | Frames Off Line | Observations |
|---|---|---|
| 1°/frame | Approximately 120, sometimes higher | Steering felt heavy and less responsive but was generally manageable. |
| 10°/frame | Approximately 290 | Steering was significantly sharper, making precise control more difficult and requiring frequent corrections. |

At `TURN_RATE = 1.0`, the vehicle changed its heading gradually. Although steering felt heavy, maintaining control was generally easier.

At `TURN_RATE = 10.0`, even short steering inputs produced substantial changes in heading. The main difficulty was maintaining continuous control and avoiding excessive corrections.

These observations demonstrate the trade-off between steering responsiveness and controllability.

## 5. Limitations of Discrete Keyboard Steering

The current keyboard controller supports only three steering commands:

- `-1.0` — full left steering
- `0.0` — straight
- `+1.0` — full right steering

The heading change is determined by:


```math
\Delta\theta = u \times \text{TURN\_RATE}
```
  

At the default turn rate of 4° per frame, the available heading changes are limited to −4°, 0°, and +4° per frame.

Because intermediate steering strengths are unavailable, small corrections must be approximated through short full-steering inputs followed by neutral steering. This makes precise adjustments difficult and can produce overshooting or repeated corrections.

The difficulty becomes more noticeable at higher turn rates because each steering input produces a larger angular change. Vehicle speed also affects controllability by determining how far the car travels between steering updates.

## 6. Experimental Limitations and Conclusion

The reported off-line-frame counts are approximate observations from manual-driving tests. They indicate how many frames the vehicle's center was outside the dark track line, rather than the number of separate track departures.

Because the total frame counts and repeated-trial statistics were not recorded, the observations should not be interpreted as precise tracking-error rates or evidence of an optimal control configuration.

The experiments demonstrate that vehicle controllability depends on the interaction between forward speed, steering sensitivity, and steering-command resolution.

**The principal finding is that responsive steering alone does not guarantee accurate control. Effective trajectory following requires sufficiently precise and stable corrections.**

Following the experiments, the original configuration was restored to `TURN_RATE = 4.0` and an initial speed of `2.0` pixels/frame.
