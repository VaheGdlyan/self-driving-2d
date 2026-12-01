# Step 10 — Measure and Improve

**Status:** Wobble meter and Challenge A tested; Challenges B–H pending.  
**Scope:** Complete both required challenges (A, B) and **all** extensions (C–H).  
**Source:** Assignment 1, Step 10 (pp. 16–18).

## 1. Wobble Meter — Completed

The meter quantifies steering-command variation rather than tracking accuracy or physical vehicle motion. After every `car.move(steer)`, the simulation accumulates the absolute change from the preceding command and updates the frame count:

```python
wobble += abs(steer - prev_steer)
prev_steer = steer
frames += 1
```

The displayed metric is `average_wobble = wobble / frames if frames > 0 else 0.0`, alongside the off-line counter. `wobble`, `prev_steer`, and `frames` initialize to zero and reset on `R`. This is a **cumulative average since reset**; measurements must be recorded at the end of the same three-lap interval for fair comparison. Lower wobble alone does **not** establish better line following.

## 2. Challenge A — Proportional Steering — Tested

### Implementation

The new controller uses five sensors (`SENSOR_ANGLES = [-40, -20, 0, 20, 40]`) at `SENSOR_DISTANCE = 25` pixels. Each sensor samples the track's pixel color and returns a Boolean indicating whether it detects the dark line. `zip()` associates readings with their known angular offsets; only the angles with `True` readings contribute to the estimated line direction.

```python
def brain(readings):
    global last_steer  # Preserve the previous command across frames.
    active_angles = []  # Store angles of sensors detecting the line.
    for angle, detected in zip(SENSOR_ANGLES, readings):  # Pair each angle with its reading.
        if detected:  # Only use sensors that see the dark track.
            active_angles.append(angle)  # Retain the corresponding sensor angle.
    if active_angles:  # Update steering only when at least one sensor sees the line.
        error = sum(active_angles) / len(active_angles)  # Mean direction of the detected line.
        steer = KP * error  # Scale the estimated error by proportional gain.
        last_steer = max(-1.0, min(1.0, steer))  # Clamp and remember the command.
    return last_steer  # Keep the previous command if the line is not detected.
```

The gain `KP` determines response strength: too small undercorrects; unnecessarily large values can produce more abrupt corrections. Steering is limited to `[-1, 1]`, consistent with `Car.move()`. **Source-code check before commit:** retain the line-level explanatory comments required by the assignment.

### Controller comparison — Speed 4, three laps

| Measurement | Bang-bang | Proportional (`KP = 0.03`) |
|---|---:|---:|
| Sensors | 2 (`±30°`) | 5 (`−40°` to `+40°`) |
| Off-line frames | 0 | 0 |
| Average wobble | ~0.370–0.380 | ~0.125 |

The proportional setup reduced average wobble by **approximately 66–67%** with no observed loss of tracking accuracy in this run. Its steering commands took intermediate values (typically around `±0.3`, reaching about `±0.6` on tighter oval sections), unlike bang-bang's `−1/0/+1`. **Limitation:** Both the algorithm and sensor layout changed, so this comparison does not isolate the effect of the control law alone.

### Gain tuning — Three-lap runs at speeds 5 and 8

Original oval, five sensors, 25-pixel sensing distance; reset between runs.

| `KP` | Speed 5: off-line | Speed 5: wobble | Speed 8: off-line | Speed 8: wobble |
|---:|---:|---:|---:|---:|
| 0.01 | 787 | 0.008 | **Failed to complete** | ~0.008* |
| 0.03 | 0 | 0.110 | 121 | 0.047 |
| **0.05** | **0** | **0.210** | **0** | **0.185–0.190** |
| 0.08 | 0 | 0.355 | 0 | 0.295 |
| 0.15 | 0 | 0.440–0.450 | 0 | 0.390–0.400 |

*The speed-8 run at `KP = 0.01` did not finish three laps; its observed wobble is not directly comparable to completed runs.*

**Historical method note.** The project's experimental record places gain tuning before Challenge B's lost-line stop. Git history shows that the earlier Step 9 controller had no 30-frame stop, but the gain table and stop first appear together in commit `793331e`; the exact order of individual runs cannot be independently established from commits. Under the earlier reported behavior, no line detection retained the previous steering command, so the vehicle could continue moving and potentially recover. The current implementation stops after 30 consecutive frames in which no sensor detects the line; a newer safety-enabled replay may therefore terminate before reproducing a historical lap result. “Frames off line” instead counts frames when the vehicle's center is outside the dark track. These are different measurements.

**Analysis and decision.** At `KP = 0.01`, corrections were too weak to keep the vehicle reliably on the track, despite very low wobble. At `KP = 0.03`, speed 5 succeeded, but speed 8 still recorded 121 off-line frames. Gains of `0.05`, `0.08`, and `0.15` all achieved zero off-line frames at both speeds; however, wobble rose as gain increased. **Selected `KP = 0.05`**: the smallest tested gain achieving zero off-line frames at both speeds, with less wobble than the larger successful gains. This is the **best tested choice under these conditions**, not a globally optimal gain. Set the retained configuration to `KP = 0.05` before Challenge B.

## 3. Challenge B — Fail Safely When the Line Is Lost — Completed

### Objective and Implementation

The proportional controller previously retained its last steering command when all sensors lost the track, potentially allowing indefinite movement without reliable perception.

A supervisory safety mechanism was implemented using two state variables:

- `lost_frames`: counts consecutive frames during which all five sensors return `False`.
- `line_lost_stop`: latches the safety-stop condition until an explicit reset.

During autonomous operation, `not any(readings)` increments the counter; any successful line detection resets it to zero. After **30 consecutive lost-line frames** (approximately 0.5 seconds at 60 FPS), the system sets `car.speed = 0.0`, suppresses steering, and displays `LINE LOST: STOPPED`.

The stopped state persists independently of subsequent sensor readings. Speed-increase commands and autopilot toggling cannot bypass it; `R` clears the fault and restores the vehicle. Switching to manual mode before the threshold also clears the incomplete detection counter, preventing stale measurements from carrying into a new autonomous session.

### Functional Validation

| Test | Result |
|---|---|
| Stop and display warning after 30 consecutive lost-line frames | PASS |
| Manually leave the track, then activate autopilot | PASS |
| Prevent restart through Up arrow or autopilot toggle | PASS |
| Restore operation and reset counters using `R` | PASS |
| Reset consecutive-loss counter when detection resumes before threshold | PASS |

**Result:** All five validation tests passed. The system reliably detected persistent line loss, entered a latched stopped state, and recovered through an explicit reset.

### Connection to Step 5 — Uber Autonomous-Vehicle Failure (2018)

The [2018 Uber autonomous-vehicle failure](https://www.ntsb.gov/investigations/AccidentReports/Reports/HAR1903.pdf) illustrated how unreliable perception and inadequate hazard-response safeguards can leave insufficient time to avoid a collision. Similarly, our original controller continued steering using its previous command after losing the track. Challenge B introduces a bounded lost-detection interval and a persistent safety stop, demonstrating a simplified fallback mechanism that prevents indefinite autonomous movement without line detection.

### Engineering Conclusion

Challenge B separates **motion control** from **safety supervision**: the proportional controller determines steering, while the safety mechanism can independently prohibit movement.

**Limitation:** The 30-frame threshold depends on simulation frame rate, and setting speed directly to zero does not model physical braking distance or guarantee collision avoidance. This is a validated simulation safeguard, not a production-grade vehicle safety system.



## 4. Challenge D — Lap Timer — Completed

### Implementation

Implemented a checkpoint-based lap detection mechanism using the vehicle's position and `pygame.time.get_ticks()` for elapsed-time measurement.

A lap is registered only after two conditions are satisfied:

1. The vehicle visits a designated checkpoint on the opposite side of the oval, within a 70-pixel radius and while on the track.
2. The vehicle subsequently crosses the start/finish gate from left to right, within a 40-pixel vertical tolerance.

The `checkpoint_reached` flag acts as a state variable, preventing repeated or premature lap counts. Each valid crossing increments `lap_count`, records the elapsed time in seconds, and rearms the detector for the next circuit. Pressing `R` resets all lap-related state.

### Validation and Outcome

The timer was functionally tested during autonomous driving. Lap detection, elapsed-time display, and reset behavior operated as intended.

**Engineering significance:** The checkpoint-and-gate approach provides more reliable lap identification than proximity-only detection. It also establishes the timing infrastructure needed to evaluate adaptive-speed control in Challenge C.

**Limitation:** Checkpoint and gate coordinates are specific to the original oval and must be recalibrated for the custom track in Challenge E. Timing uses elapsed wall-clock time and therefore depends on execution conditions.


## 5. Challenge E — Custom Track — Completed

### Implementation

Designed and integrated a custom technical circuit within the existing 900 × 600 Pygame environment, replacing the original oval through a configurable track-selection mechanism.

The circuit is constructed using `pygame.draw.lines()` with `closed=True` and a nominal width of **30 pixels**. Its geometry combines straight sections, curved transitions, and two designated sharp-turn challenges (T1 and T2), with rounded corner paths adapted to the vehicle's turning limitations.

Initial rendering tests revealed discontinuities at several polyline joins. These were corrected by reinforcing the track centerline with filled circles, producing a continuous sensor-readable surface without modifying the controller or vehicle dynamics.

The start/finish gate and checkpoint were repositioned to preserve compatibility with the existing lap timer. The original oval remains available for baseline experiments.

![Custom track validation — three autonomous laps](assets/step-10-custom-track-validation.png)

*Figure 1. Custom technical circuit after rendering corrections.
The unchanged proportional controller completed three laps at
2 px/frame with zero off-line frames.*

### Experimental Validation

The existing five-sensor proportional controller (`KP = 0.05`, sensor distance 25 px) was tested on the custom circuit **without modifying its control logic**.

| Metric | Observed result |
|---|---|
| Vehicle speed | 2 px/frame |
| Completed autonomous laps | 3 |
| Frames off line | **0** |
| Displayed average wobble | ~0.093 |
| Last recorded lap time | 15.31 s |

The wobble value represents the cumulative average visible in the captured simulation state, rather than a separately recorded finish-line measurement.

### Engineering Conclusion

The unchanged proportional controller successfully navigated the custom circuit for three consecutive laps without leaving the track. The experiment demonstrates that the existing control architecture can generalize beyond the original oval under the tested conditions.

The circuit also establishes a more demanding environment for evaluating adaptive speed, sensing robustness, and obstacle avoidance in subsequent challenges.

**Limitation:** Successful navigation was verified at 2 px/frame; reliable performance at higher speeds has not yet been established.



## 5. Challenge C — Adaptive Speed Control — Completed

### Implementation

Implemented an error-dependent speed controller alongside the existing five-sensor proportional steering system (`KP = 0.05`).

The controller estimates the line's direction from active sensor angles and adjusts target speed according to the magnitude of the estimated error:

$$
v_{\text{target}} = v_{\max} - (v_{\max} - v_{\min}) \cdot \frac{\min(|e|, 40)}{40}
$$
  
Normal adaptive speed is bounded between **2.0 and 4.0 px/frame**, with acceleration and deceleration limited to `0.05` and `0.12 px/frame²`, respectively. Larger directional errors reduce target speed; smaller errors permit faster movement. Undefined perception cannot cause acceleration, and the existing lost-line safety stop overrides speed control.

A configurable fixed/adaptive mode preserves the ability to conduct controlled comparisons without modifying the steering algorithm.

### Experimental Evaluation

Conducted two three-lap autonomous runs on the custom circuit using identical sensor geometry, proportional gain, and safety settings.

| Metric | Fixed speed | Adaptive speed |
|---|---:|---:|
| Speed (px/frame) | 2.0 | 2.0–4.0 |
| Completed laps | 3 | 3 |
| Average lap time | 15.24 s | 8.64 s |
| Off-line frames | 0 | 0 |
| Average wobble | ~0.090–0.100 | ~0.070 |

Adaptive speed reduced average lap time by **43.3%** (6.60 seconds per lap) while maintaining zero recorded off-line frames. Average steering-command variation also decreased by approximately **22–30%**, depending on the fixed-speed wobble estimate used.

### Engineering Conclusion

The experiment demonstrates that regulating speed through estimated line-direction error can improve lap efficiency without sacrificing tracking accuracy under the tested conditions. The controller uses stronger corrections as a signal to reduce speed, while allowing acceleration when the detected line is approximately centered.

**Limitations:** The approach estimates directional error rather than physical road curvature. Results establish improvement over fixed-speed driving at 2.0 px/frame, not over every possible constant speed. Wobble is measured per frame, so differences should not be interpreted directly as physical ride comfort.



## 6. Challenge F — Noisy Sensors and Temporal Filtering — Completed

### Implementation

Introduced independent Boolean sensor corruption with a 5% flip probability per reading. Implemented three sensing modes: `CLEAN`, `NOISY`, and `FILTERED`.

The filtering mode applies a stateful three-frame confirmation rule independently to each of the five sensors. Changed readings are accepted only after three consecutive observations. Filter history resets on mode switching and vehicle reset. Existing proportional steering, adaptive speed, and latched lost-line safety remain integrated.

### Experimental Evaluation

Three-lap driving comparisons were performed on the custom circuit using proportional steering (`KP = 0.05`) and adaptive speed (2–4 px/frame).

| Metric | CLEAN | NOISY | FILTERED |
|---|---:|---:|---:|
| Mean lap time | 8.65 s | 9.20 s | 9.49 s |
| Observed off-line frames | 0 | 11–25 | 9 |
| Average wobble | 0.075 | 0.260 | 0.085 |

Temporal filtering reduced average steering-command variation by **67.3%** relative to unfiltered noise, while increasing average lap time by **3.2%**. The filtered run also recorded fewer off-line frames than the reported noisy runs.

### Engineering Conclusion

Three-frame temporal filtering substantially suppressed noise-induced steering variation and maintained near-baseline smoothness. However, confirming genuine sensor changes introduces up to two additional frames of response delay, potentially reducing tracking responsiveness and affecting lost-line detection.

The observed tracking improvement is preliminary because noise-driven results varied between runs. These findings demonstrate a measurable trade-off between sensor-noise rejection, control smoothness, and driving efficiency rather than establishing universally superior filtering performance.

## 7. Challenge G — Obstacle Detection and Emergency Stop — Completed

### Implementation

Implemented a checkpoint-triggered obstacle scenario on the custom circuit. A red rectangular obstacle appears on the left straight after the vehicle enters the existing lap checkpoint. The `O` key enables or disables the scenario.

Obstacle perception operates independently of the five line-following sensors. A forward-facing red-pixel detector and a conservative vehicle-body clearance check support collision prevention.

Upon detecting a hazard, the system latches an emergency stop, setting speed and steering to zero before vehicle movement. The stop cannot be overridden by driving controls or sensing-mode changes; pressing `R` resets the safety state and scenario.

### Validation

Challenge G passed ten bounded headless verification checks covering obstacle activation, detection, collision clearance, safety persistence, reset behavior, and compatibility with existing functionality.

Subsequent manual driving tests confirmed successful autonomous navigation before obstacle appearance, detection on approach, collision-free stopping, and controlled reset.

### Engineering Conclusion

The system successfully demonstrated a dynamic environmental hazard response through independent obstacle perception and safety-supervised motion control.

Collision prevention was verified within the simulator's simplified geometry and instantaneous-stop model. The implementation does not represent physical braking dynamics or establish real-world obstacle-detection reliability.


## 8. Challenge H — Extended Sensor Look-Ahead — Completed

### Experimental Setup

Investigated the effect of line-sensor look-ahead distance at a fixed vehicle speed of 10 px/frame, using clean sensor readings and proportional steering (`KP = 0.05`).

Initial trials on the technical custom circuit could not complete a full lap at any tested distance. The vehicle's maximum heading change of 4° per frame corresponds to an approximate minimum turning radius of 143 px at this speed, indicating a motion-model constraint.

To evaluate sensor placement under more suitable track geometry, the experiment was repeated on the original oval without modifying the steering controller.

### Experimental Results

| Sensor distance | Lap time | Off-line frames | Average wobble |
|---|---:|---:|---:|
| 25 px | 2.85 s | 39 | 0.0115–0.130* |
| 40 px | 2.87 s | 53 | 0.155 |
| 60 px | 2.83 s | 33 | 0.150–0.158 |
| 80 px | 2.75 s | 0 | 0.340 |

*The reported 25-pixel wobble range requires decimal confirmation.*

The 80-pixel configuration achieved zero observed off-line frames and a 3.5% shorter lap time than the 25-pixel baseline. However, it also produced greater average steering-command variation.

### Engineering Conclusion

Extended look-ahead improved high-speed tracking accuracy in the best-performing tested configuration, but the relationship between sensing distance and performance was non-monotonic.

The experiment illustrates a trade-off between tracking accuracy and steering smoothness, while the custom-circuit failures demonstrate that sensor placement cannot overcome vehicle turning-radius constraints.

The findings apply to the tested simulation configurations and do not establish a universally optimal sensor distance.

## AI Assistance Disclosure

AI tools were used in this final documentation pass to discover and verify technical sources, clarify and draft citation and disclosure text. Earlier project records also document AI conceptual tutoring and documentation review. AI assistance is acknowledged as part of the development process, not presented as independent experimental evidence. This disclosure does not establish authorship of earlier code, research prose, or measurements.
