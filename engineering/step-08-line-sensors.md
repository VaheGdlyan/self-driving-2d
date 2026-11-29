# Step 8 — Line Sensors (SENSE)

## 1. Objective

Implement two virtual line sensors that detect whether their sampling points lie on the dark track. Validate their behavior and evaluate how sensor distance and angular placement affect the information available for autonomous steering.

## 2. Implementation

**File:** `main.py`

Default configuration:

```python
SENSOR_ANGLES = [-30, 30]
SENSOR_DISTANCE = 25
```

Two functions implement the sensing system:

- **`sensor_points(car)`** — calculates sensor coordinates relative to the vehicle's position and heading.
- **`read_sensors(car, track)`** — uses `on_line()` to classify each sampled point and returns `[left, right]` Boolean readings.

Sensor coordinates are calculated as:

$$
x_s = x + d\cos(\theta + \alpha)
$$

$$
y_s = y + d\sin(\theta + \alpha)
$$

Where:

- `d` — sensor distance.
- `θ` — vehicle heading.
- `α` — relative sensor angle.

Angles are converted to radians before applying trigonometric functions.

Both sensors are visualized as blue points that move and rotate with the vehicle. Sensing operates on the separate track surface, independently of rendered objects.

## 3. Functional Validation

Manual driving confirmed all four sensor states:

| Readings `[left, right]` | Observation |
|---|---|
| `[True, True]` | Both sensors detect the line |
| `[True, False]` | Left sensor detects the line |
| `[False, True]` | Right sensor detects the line |
| `[False, False]` | Neither sensor detects the line |

During steering, the sensors rotate with the vehicle, frequently causing one sensor to leave the line while the other remains on it.

**Important limitation:** `[False, False]` does not necessarily mean the vehicle is off-track. The track may pass between the two sensor points.

## 4. Configuration Experiments

Experiments were performed under manual control, retaining the default vehicle movement settings.

### 4.1 Distance comparison

| Configuration | Observations |
|---|---|
| **10 px, ±30°** | Sensors stayed close to the vehicle and frequently detected the line, but provided limited look-ahead information. |
| **60 px, ±30°** | Greater forward reach caused excessive lateral separation. Both sensors frequently missed the track even when the vehicle remained correctly positioned. |

### 4.2 Angle comparison

| Configuration | Observations |
|---|---|
| **25 px, ±10°** | Narrow placement produced frequent simultaneous detection, but limited lateral distinction and directional information. |
| **25 px, ±60°** | Sensors spread toward the vehicle's sides, reducing forward coverage and frequently missing the narrow track. This appeared particularly unsuitable for line following. |

### 4.3 Visual evidence

**Default — 25 px, ±30°**

![Default sensor configuration](assets/sensors-default-d25-a30.png)

*Figure 1. Baseline configuration with moderate forward reach and lateral separation.*

**Long distance — 60 px, ±30°**

![Long-distance sensor configuration](assets/sensors-long-distance-d60-a30.png)

*Figure 2. Increased separation causes both sensors to miss the track despite correct vehicle positioning.*

**Wide angle — 25 px, ±60°**

![Wide-angle sensor configuration](assets/sensors-wide-angle-d25-a60.png)

*Figure 3. Large angular offsets place the sensors predominantly toward the sides.*

## 5. Engineering Findings

The experiments demonstrated three key trade-offs:

1. **Look-ahead vs. local detection:** Short-distance sensors provide nearby measurements but limited advance information.
2. **Lateral coverage vs. track detection:** Excessive sensor separation can cause both sensors to miss a narrow track.
3. **Detection vs. understanding:** Two Boolean readings cannot uniquely determine the vehicle's track-relative position, heading error, or upcoming curvature.

Sensor measurements can be technically correct while remaining insufficient for reliable steering decisions.

Potential improvements include sensor-history tracking, additional sensors, and controllers that estimate the vehicle's alignment relative to the track.

## 6. Conclusion

The SENSE component was implemented and validated successfully. All four Boolean sensor states were observed, and the configuration experiments demonstrated the importance of sensor geometry.

The default **25 px, ±30°** configuration is retained as a reasonable baseline, not a proven optimum.

**Key conclusion:** Sensor placement and control logic must be designed together. Accurate local measurements alone do not guarantee sufficient information for autonomous driving.

**Next:** Step 9 — implement `brain()` to convert sensor readings into steering decisions. 