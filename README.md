# Self-Driving 2D

A Python/Pygame line-following vehicle with proportional steering, adaptive speed, and latched safety stops. The project explores how sensing, control, and safety supervision interact in a small, measurable 2D simulation.

## Working prototype

[![Custom-track simulator screenshot; open the final demonstration video](engineering/assets/step-10-custom-track-validation.png)](engineering/assets/self-driving-2d-system-demo.mp4)

[Watch the final system demonstration](engineering/assets/self-driving-2d-system-demo.mp4)

The recording shows manual and autonomous driving, speed and sensing modes, and the obstacle and lost-line stops. The screenshot is from a separate three-lap custom-track validation; the historical experiments below are documented in the engineering report, not presented as video measurements.

## System architecture

```mermaid
flowchart LR
    E[Track pixels and obstacle] --> L[Five line sensors]
    E --> O[Forward obstacle scan and clearance check]
    L --> F[Clean, noisy, or filtered readings]
    F --> P[Line-direction estimate]
    P --> C[Proportional steering and optional adaptive speed]
    F --> S[Safety supervision]
    O --> S
    C --> S
    S --> V[Turn and move vehicle]
    V --> E
```

Five forward-looking sensors sample a separate track surface. The controller averages the angles of sensors that detect the dark line, multiplies that error by `KP`, and clamps the steering command. Adaptive speed, when enabled with autopilot, uses the estimated line direction to set a target between 2 and 4 px/frame. A forward red-pixel scan and next-move clearance check detect the checkpoint-triggered obstacle independently of line sensing. Safety supervision overrides motion after 30 consecutive frames without line detection or an obstacle hazard; either stop remains latched until reset.

## Capabilities

| Capability | Implementation |
|---|---|
| Driving and control | Manual steering or five-sensor proportional autopilot (`KP = 0.05` by default) |
| Speed and timing | Fixed speed or adaptive speed; checkpoint-armed lap timing |
| Tracks | Custom circuit by default; original oval available through configuration |
| Sensor modes | Clean readings, independent 5% Boolean flips, or three-frame temporal filtering of noisy readings |
| Safety | Latched lost-line and obstacle stops; explicit reset required |
| Experiments | Gain tuning, noisy sensing, adaptive speed, and high-speed sensor look-ahead |

## Experimental evidence

The figures below are the reported observations in [Step 10: Measure and Improve](engineering/step-10-measure-and-improve.md), under the stated track and controller settings. They are limited trials, not statistical performance guarantees. “Wobble” is the cumulative mean absolute frame-to-frame change in steering **command**, not a measure of physical ride comfort. “Off-line frames” counts frames in which the vehicle center is outside the dark track.

| Experiment and configuration | Reported observation |
|---|---|
| Gain tuning: oval, five sensors at 25 px, three-lap runs | At 8 px/frame, `KP = 0.03` recorded 121 off-line frames; `KP = 0.05` recorded 0. The latter was the lowest tested gain with zero off-line frames at both 5 and 8 px/frame. |
| Adaptive versus fixed speed: custom circuit, three laps per setting | Mean lap time: 15.24 s at fixed 2 px/frame versus 8.64 s with adaptive 2–4 px/frame (43.3% shorter); 0 off-line frames in both runs. |
| Noisy versus filtered sensing: custom circuit, 5% flip probability, three laps per mode | Average steering-command variation: 0.260 noisy versus 0.085 filtered (67.3% lower); mean lap time: 9.20 versus 9.49 s. |
| Sensor look-ahead: oval, fixed 10 px/frame | At 25 px look-ahead, 39 off-line frames; at 80 px, 0. The 80 px run had greater steering-command variation. |
| Checkpoint-triggered obstacle | Bounded headless checks and manual tests reported detection and a stop before contact in the simplified simulation. |

The project record places gain tuning before the 30-frame lost-line stop was introduced. Git history does not independently establish the order of the individual runs. The earlier controller could continue after losing line detection; current safety-enabled replays may stop before reproducing those historical laps. See Step 10 for methods, full tables, and limitations.

## Run locally

Use Python 3.11 and install the pinned `pygame==2.6.1` dependency. On Windows, from the repository root:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Confirm that the version shown is 3.11 before creating the environment. On macOS or Linux, use `python3.11 -m venv .venv`, then run `.venv/bin/python -m pip install -r requirements.txt` and `.venv/bin/python main.py`. Pygame requires a graphical desktop session.

| Key | Action |
|---|---|
| `Left` / `Right` | Steer manually when autopilot is off |
| `Up` / `Down` | Increase / decrease fixed speed by 0.5 px/frame; unavailable while autopilot and adaptive speed are both on |
| `A` | Toggle autopilot |
| `C` | Toggle adaptive speed (active while autopilot is on) |
| `N` | Cycle `CLEAN` → `NOISY` → `FILTERED` sensing |
| `O` | Enable or disable the checkpoint-triggered obstacle scenario |
| `R` | Reset the vehicle, counters, lap timer, filter history, and latched stops; selected modes remain set |
| `Esc` | Quit |

For an uninterrupted autonomous lap, press `O` to disable the obstacle, then `A` to enable autopilot. Leave the obstacle enabled to see it appear when the vehicle enters the checkpoint. Press `R` after either safety stop. Edit `TRACK_MODE` in [main.py](main.py) to `"oval"` or `"custom"`, and set `SENSOR_DISTANCE` there for look-ahead experiments; restart the program after changing these constants. The high-speed trials also set fixed speed to 10 px/frame. The default configuration is the custom track at 25 px look-ahead.

## Research and engineering notes

**Week 1 research:** [Driving loop](self-driving-research/step-01-self-driving-loop.md) · [Sensors](self-driving-research/step-02-sensors.md) · [SAE automation levels](self-driving-research/step-03-levels-of-automation.md) · [Autoware teardown](self-driving-research/step-04-autoware-teardown.md) · [Uber failure analysis](self-driving-research/step-05-uber-failure-analysis.md)

**Week 2 engineering:** [Starter code](engineering/step-06-starter-code.md) · [Vehicle movement](engineering/step-07-car-movement.md) · [Line sensors](engineering/step-08-line-sensors.md) · [Autonomous control](engineering/step-09-autonomous-control.md) · [Measurements and challenges](engineering/step-10-measure-and-improve.md)

## Limitations

This is a 2D educational simulation. Sensors read rendered pixels, vehicle motion uses a fixed-rate turn model, and a stop sets speed to zero immediately. The reported results apply to their documented configurations and do not establish real-world driving safety.

## Author

**Vahe Gdlyan** · [LinkedIn](https://www.linkedin.com/in/vahe-gdlyan-1415873a7/) · [Medium](https://medium.com/@gdlyanvahe31)
