# V1 System Assessment

## 1. Purpose

V1 provides a reference for judging which Phase II changes address observed constraints. This assessment separates code facts from historical trial reports; it does not rerun V1.

## 2. Existing System

The 900 × 600 Pygame environment draws an oval or rounded custom circuit on a dedicated track surface; another layer holds a checkpoint-triggered obstacle ([`make_track`, `make_obstacle_layer`](../../main.py#L119)). The nominal 60-frame/s loop reads sensors, selects commands, applies safety overrides, moves, updates metrics, and renders ([`main`](../../main.py#L350)). Motion uses no measured time step.

The [motion model](../../main.py#L58) clamps steering to $u\in[-1,1]$ and applies $\theta_{t+1}=\theta_t+4^\circ u_t$, $x_{t+1}=x_t+v_t\cos\theta_{t+1}$, and $y_{t+1}=y_t+v_t\sin\theta_{t+1}$, with $v$ in pixels/frame. Five points 25 pixels from the car, at relative angles $[-40,-20,0,20,40]^\circ$, classify track pixels as Boolean line detections ([`sensor_points`, `read_sensors`, `on_line`](../../main.py#L166)). Each reading may instead be independently flipped with probability 0.05; filtered mode accepts a changed bit after three consecutive observations ([noise and filter](../../main.py#L215)).

The [controller](../../main.py#L271) averages active sensor angles $\alpha_i$ and commands $u=\operatorname{clip}(0.05\,\overline{\alpha},-1,1)$, retaining its last command without detection. Optional [adaptive speed](../../main.py#L293) maps $|\overline{\alpha}|$ to a 2–4 px/frame target with bounded per-frame speed changes. Safety latches a stop after 30 consecutive autonomous frames without detection or an obstacle hazard; reset clears it ([loop](../../main.py#L435)). Obstacle checks combine a forward red-pixel scan with a next-move test against an inflated rectangle ([detector](../../main.py#L189), [clearance](../../main.py#L471)).

## 3. Observed Limitations

| Area | Mechanism and evidence | Engineering consequence |
|---|---|---|
| Physical model | Heading changes at most 4°/frame regardless of speed; stops set speed directly to zero ([`Car.move`](../../main.py#L65), [stop](../../main.py#L482)). The [record](../../engineering/step-10-measure-and-improve.md) reports custom-track lap failure at 10 px/frame for tested look-ahead distances. | Turning feasibility depends on speed and curvature; instantaneous stopping cannot test braking distance. These educational simplifications limit physical conclusions. |
| Sparse line observation | Five points return Boolean values; without detection the controller holds its last steer ([sensing](../../main.py#L166), [controller](../../main.py#L271)). [Two-sensor tests](../../engineering/step-08-line-sensors.md) showed all-false readings need not mean departure. | Line loss means missing samples, not proven departure. The significance of five-point ambiguity needs testing. |
| Obstacle and safety boundary | A straight-ahead pixel scan is paired with direct access to `OBSTACLE_RECT` ([detector](../../main.py#L189), [clearance](../../main.py#L471)); lost-line stopping counts frames ([loop](../../main.py#L447)). | Collision prevention is shown only for known geometry and instant stops; perception-only and time-based safety are unmeasured. |
| Evaluation | Off-line frames test the vehicle **center** against the track; “wobble” is mean absolute frame-to-frame change in steering command; lap time uses wall-clock ticks ([metrics](../../main.py#L513)). | These metrics omit vehicle-body clearance, path error magnitude, and physical comfort. The [reported trials](../../engineering/step-10-measure-and-improve.md) lack raw trajectories, random seeds, and repeat-run distributions, so reliability and noise effects remain uncertain. |

## 4. Validated Performance

These are **reported historical observations**, not fresh validation. The [Step 10 record](../../engineering/step-10-measure-and-improve.md) reports three custom-track laps at 2 px/frame with zero off-line frames using five sensors and $K_P=0.05$. On the oval, three-lap gain trials at 5 and 8 px/frame reported zero off-line frames for $K_P=0.05$; larger successful gains had greater command variation. The record places gain tuning before the lost-line stop, but Git history does not independently resolve the exact run order. Current safety-enabled replays may therefore differ.

On the custom track, one three-lap comparison reported mean lap times of 15.24 s at fixed 2 px/frame and 8.64 s with adaptive 2–4 px/frame, both with zero off-line frames. A separate noisy/filtered comparison reported steering-command variation of 0.260 versus 0.085, with mean lap times of 9.20 versus 9.49 s; noise-driven off-line counts varied. The obstacle challenge reports ten bounded headless checks plus manual observation, but their executable artifacts are not in the repository. None of these observations establishes statistical robustness or real-world safety.

## 5. Implications for V2

1. **First, define the operating envelope and measures.** Document track geometry, speed, update rate, turning feasibility, whole-body clearance, stop distance, and metric definitions before comparing designs. The custom-track high-speed failures and center-only off-line metric justify this priority.
2. **Separate truth from estimates.** Keep simulator geometry available for evaluation, while controller and safety inputs use explicit sensor observations. This is required to measure what obstacle perception contributes independently of the direct rectangle clearance check.
3. **Make trials repeatable.** Record configuration, seed, code revision, per-run outcomes, and raw traces or sufficient summaries. Repeat noise and boundary-condition trials before claiming reliability or selecting a more elaborate estimator or controller.
4. **Investigate uncertainty handling.** Test cases where point sensors miss a line or noisy/filtered readings delay its detection. Specify when continued steering or a stop is justified by the observation history.

## 6. Conclusion

V1 demonstrates a functioning closed-loop line follower with measurable improvements and bounded safety responses in its simulator. Its point sensing, frame-based motion and stopping, privileged obstacle-clearance check, and limited experimental traceability constrain conclusions beyond tested scenarios. The next questions are which speed/geometry combinations are feasible, how reliably observations represent line and obstacle state, and which metrics and repeatable trials can distinguish genuine V2 improvement from simulation shortcuts.
