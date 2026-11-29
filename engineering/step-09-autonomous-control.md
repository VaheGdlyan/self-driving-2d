# Step 9 — Autonomous Control (THINK)

## 1. Objective

Implement a rule-based controller that converts two Boolean line-sensor readings into autonomous steering commands. Evaluate track-following reliability across increasing speeds and identify the system's operational limits.

## 2. Controller Design

**Implementation:** `brain(readings)` in `main.py`

The controller uses *bang-bang control*, selecting one of three discrete steering commands: full left (`-1.0`), straight (`0.0`), or full right (`+1.0`).

### Decision table

| Left sensor | Right sensor | Interpretation | Steering |
|---|---|---|---|
| `True` | `True` | Both sensors detect the line | `0.0` |
| `True` | `False` | Line detected on the left | `-1.0` |
| `False` | `True` | Line detected on the right | `+1.0` |
| `False` | `False` | Neither sensor detects the line | Previous command |

The controller stores its previous steering command in `last_steer`. When both sensors lose the line, the previous command is retained rather than selecting a new direction without sufficient evidence.

The implementation uses `if/elif` conditions and persistent steering memory. No predictive model or continuous steering optimization is involved.

**Closed-loop architecture:** `read_sensors()` → `brain()` → `Car.move()` → updated sensor readings.

## 3. Experimental Evaluation

### 3.1 Method

The controller was evaluated on the existing elliptical track using:

- Sensor distance: **25 px**
- Sensor angles: **±30°**
- Maximum heading change: **4°/frame**
- Autonomous control enabled throughout each test

Three autonomous laps were tested at each required speed. Performance was measured using the simulation's cumulative `frames_off_line` counter, which increments whenever the vehicle center lies outside the dark track.

### 3.2 Results

| Speed (px/frame) | Off-line frames | Outcome |
|---|---:|---|
| 2 | 0 | Pass |
| 4 | 0 | Pass |
| 6 | 0 | Pass |
| 8 | 0 | Pass |
| 9* | 8 | Startup deviation |
| 10 | 132 | Fail |
| 12 | 232 | Fail |

*Speed 9 was an additional experiment beyond the required test speeds.*

**Highest verified zero-error speed: 8 px/frame.**

The controller successfully completed three autonomous laps at speeds 2–8 without leaving the track. At speeds 10 and 12, track departures increased substantially.

### 3.3 Speed-9 investigation

Speed 9 revealed sensitivity to initial conditions:

- A manual-to-autopilot transition produced a run with zero off-line frames.
- Starting directly in autopilot from the reset position produced **8 off-line frames**, concentrated around the first sharp turn.
- Subsequent laps completed without additional departures.
- Resetting the controller's steering memory did not eliminate the observed startup deviation.

These observations suggest that initial vehicle alignment and the resulting steering trajectory influence performance near the speed limit. The exact cause remains unverified.

The results distinguish **startup reliability** from the ability to maintain track following after the vehicle has entered a favorable trajectory.

## 4. Autonomous Demonstration

A screen recording documents **three consecutive autonomous laps at speed 2**, with zero off-line frames.

**[Watch the autonomous three-lap demonstration](assets/step-09-autonomous-three-laps.mp4)**

https://github.com/user-attachments/assets/6cb750b1-4c9f-4421-9afb-2961b55c72b3



The recording provides visual evidence of the integrated SENSE → THINK → ACT loop operating without manual steering.

## 5. Engineering Analysis

The experiments demonstrate three principal limitations:

1. **Discrete steering:** The controller applies full steering corrections rather than proportional adjustments, which can produce oscillation and overshooting.
2. **Speed-dependent turning capability:** Increasing speed while keeping the maximum angular change fixed increases the effective turning radius, reducing the vehicle's ability to follow sharp curvature.
3. **Limited perception and memory:** Two Boolean sensors cannot uniquely determine track-relative position or heading. Retaining the previous steering command during `[False, False]` provides continuity but does not guarantee recovery.

The speed-9 observation further indicates that performance cannot be characterized by speed alone; initial conditions can affect the resulting trajectory.


## 6. Conclusion

The autonomous controller was implemented and validated successfully, producing the required **three clean laps at speed 2**.

The vehicle maintained zero off-line frames through speed 8. Performance degraded at higher speeds, while speed 9 demonstrated a notable startup-dependent failure mode.

**Key finding:** A logically correct reactive controller can achieve reliable autonomous tracking within a limited operating range, but robustness depends on sensor information, control resolution, vehicle dynamics, and initial conditions.
