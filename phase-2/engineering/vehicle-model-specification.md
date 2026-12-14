# Vehicle model specification — initial implementation contract

**Status:** proposed implementation contract; no simulation or hardware validation. This document fixes the initial choices derived from [mechanics](../research/03-vehicle-dynamics.md), [force generation](../research/04-vehicle-physical-model.md), and [numerical treatment](../research/05-numerical-dynamics.md). Values and test thresholds below are provisional assumptions for a hypothetical reference vehicle, not competition-hardware measurements. AI assistance in this engineering document must be disclosed as required by the assignment.

## 1. Scope, frames, and operating domain

Use one planar, rigid, force-based single-track vehicle on level ground in still air. World axes are $(X,Y)$; body $x$ is forward, $y$ left, $z$ up. Positive heading, yaw rate, and front steering are counterclockwise. The body origin is the center of mass (CG). Front and rear equivalent axles are at $(l_f,0)$ and $(-l_r,0)$ in body coordinates. Angles are radians; all physical quantities use SI units. Axle forces are in wheel frames; the rear wheel frame coincides with the body frame. Tire slip is local velocity direction minus wheel direction, so positive lateral force opposes positive slip.

The supported initial domain is **forward driving, stopping, and restarting**. Reverse driving, sustained reverse tire behavior, grades, crosswind, and collision forces are unsupported. A negative body longitudinal speed beyond numerical tolerance is a reported domain violation, not a value to clip unconditionally. Exact zero velocity is allowed. The model has no wheel-spin, suspension, pitch, or roll states; normal loads are static.

## 2. State, input, and parameters

$$
\mathbf s=[X,Y,\theta,v_x,v_y,\omega,\delta,\tau_m,\tau_b]^{\mathsf T},\qquad
\mathbf u=[u_\delta,u_t,u_b]^{\mathsf T}.
$$

$X,Y$ are CG position (m), $\theta$ heading (rad), $v_x,v_y$ body velocity (m/s), $\omega$ yaw rate (rad/s), $\delta$ actual front steering (rad), $\tau_m$ motor-shaft torque (N m), and $\tau_b$ **total effective wheel-side** brake torque (N m). Commands are dimensionless: $u_\delta\in[-1,1]$ and $u_t,u_b\in[0,1]$. Input is held constant over each physics step. Initial actuator states must satisfy $|\delta|\leq\delta_{\max}$, $0\leq\tau_m\leq\tau_{m,\max}$, and $0\leq\tau_b\leq\tau_{b,\max}$.

The table is the complete initial parameter inventory. All numeric values are **assumed reference values**, except $g$, which is a conventional Earth-gravity approximation; none are calibrated to hardware. The listed ranges are model admissibility constraints, not measured uncertainty intervals. $h_{CG}$ belongs only to a deferred load-transfer extension.

| Symbol | Meaning | Unit | Admissible range | Reference value / provenance |
|---|---|---|---|---|
| $m$ | mass | kg | $>0$ | 1.5; assumed |
| $I_z$ | CG yaw inertia | kg m² | $>0$ | 0.030; assumed |
| $l_f,l_r$ | CG to front/rear axle | m | each $>0$ | 0.16, 0.14; assumed; $L=l_f+l_r$ |
| $g$ | gravity | m/s² | $>0$ | 9.81; conventional approximation |
| $C_f,C_r$ | axle cornering stiffness | N/rad | each $\geq0$ | 12, 14; assumed |
| $\mu_f,\mu_r$ | effective axle friction | 1 | each $\geq0$ | 0.8, 0.8; assumed |
| $r_w$ | effective wheel radius | m | $>0$ | 0.030; assumed |
| $G$ | motor-to-wheel torque ratio | 1 | $>0$ | 4; assumed |
| $\eta$ | motoring efficiency | 1 | $(0,1]$ | 0.8; assumed |
| $q_{d,f},q_{d,r}$ | drive allocations | 1 | each $\geq0$, sum 1 | 0, 1; assumed rear drive |
| $q_{b,f},q_{b,r}$ | brake allocations | 1 | each $\geq0$, sum 1 | 0.5, 0.5; assumed |
| $C_{rr}$ | rolling coefficient | 1 | $\geq0$ | 0.015; assumed |
| $\rho$ | air density | kg/m³ | $\geq0$ | 1.2; assumed |
| $C_d$ | drag coefficient | 1 | $\geq0$ | 0.8; assumed |
| $A$ | reference drag area | m² | $\geq0$ | 0.0375; assumed; $C_dA=0.030$ m² |
| $\delta_{\max}$ | steering magnitude limit | rad | $(0,\pi/2)$ | 0.45; assumed |
| $\dot\delta_{\max}$ | steering rate limit | rad/s | $>0$ | 2.0; assumed |
| $T_\delta,T_m,T_b$ | steering/motor/brake response times | s | each $>0$ | 0.12, 0.15, 0.10; assumed |
| $\tau_{m,\max}$ | motor-shaft torque limit | N m | $\geq0$ | 0.15; assumed |
| $\tau_{b,\max}$ | total wheel-side brake-torque limit | N m | $\geq0$ | 0.25; assumed |
| $v_\varepsilon$ | slip regularization speed | m/s | $>0$ | 0.20; assumed |
| $v_b$ | brake smoothing speed | m/s | $>0$ | 0.10; assumed |
| $v_{rr}$ | rolling smoothing speed | m/s | $>0$ | 0.10; assumed |
| $\Delta t$ | fixed physics step | s | $>0$ | 0.005; provisional hypothesis |
| $T_c$ | controller update period | s | $>0$, aligned to physics boundaries | 0.020; provisional testing schedule |
| $h_{CG}$ | CG height, deferred load transfer only | m | $\geq0$ | unset; requires geometry or measurement |

Do not include $h_{CG}$ in the initial force calculation. Rendering target (60 frames/s) and diagnostic tolerances are simulation settings, not physical parameters. A controller need not run at the illustrative $T_c$ if its updates align with physics-step boundaries.

## 3. Continuous-time derivative and computational sequence

At **each** derivative evaluation, including every RK4 stage, compute the following from that stage's full state and held input. Do not reuse start-of-step forces.

1. Validate finite state, command, and parameters; verify command ranges and actuator-state bounds. A stage outside the supported forward domain is flagged for diagnostics. Numerical stage excursions must not be silently made into physical states.
2. Compute front/rear body-frame axle velocities, then rotate the front velocity into its wheel frame:

   $$\mathbf V_f^b=(v_x,v_y+\omega l_f),\quad \mathbf V_r^w=(v_x,v_y-\omega l_r),\quad \mathbf V_f^w=R(-\delta)\mathbf V_f^b,$$

   where $R(\phi)=\begin{bmatrix}\cos\phi&-\sin\phi\\\sin\phi&\cos\phi\end{bmatrix}$. Flag $V_{xi}^w<-10^{-6}$ m/s as a local reverse-slip domain violation, even when body $v_x$ remains nonnegative.
3. Form regularized wheel-frame slip and lateral requests, with $i\in\{f,r\}$:

   $$\alpha_i=\operatorname{atan2}\!\left(V_{yi}^w,\sqrt{(V_{xi}^w)^2+v_\varepsilon^2}\right),\quad F_{yf,\mathrm{req}}^w=-C_f\alpha_f,\quad F_{yr,\mathrm{req}}^w=-C_r\alpha_r.$$

   At exact rest, $\alpha_i=0$. This regularization is defined numerically at zero speed but is not a reverse-driving tire law.
4. Compute actual-torque requests. Braking has **command** priority: $u_t^{\mathrm{eff}}=0$ when $u_b>0$, otherwise $u_t^{\mathrm{eff}}=u_t$. Residual $\tau_m$ remains until it decays. For each axle,

   $$F_{xi,\mathrm{req}}^w=q_{d,i}\frac{\tau_mG\eta}{r_w}-q_{b,i}\frac{\tau_b}{r_w}\tanh\!\left(\frac{V_{xi}^w}{v_b}\right).$$

   The second term is the **signed** brake force. It uses total $\tau_b$ times that axle's brake fraction and its own wheel-frame longitudinal velocity. Do not separately subtract a brake magnitude.
5. Apply static normal loads and independent axle friction projections to the combined requests:

   $$F_{zf}=\frac{mgl_r}{L},\quad F_{zr}=\frac{mgl_f}{L},\quad L=l_f+l_r,\quad B_i=\mu_iF_{zi},$$
   $$\mathbf F_{i,\mathrm{req}}^w=(F_{xi,\mathrm{req}}^w,F_{yi,\mathrm{req}}^w),\quad
   \lambda_i=\begin{cases}1,&\|\mathbf F_{i,\mathrm{req}}^w\|=0,\\\min(1,B_i/\|\mathbf F_{i,\mathrm{req}}^w\|),&\text{otherwise},\end{cases}\quad
   \mathbf F_i^w=\lambda_i\mathbf F_{i,\mathrm{req}}^w.$$

6. Calculate resistance **once, outside** tire projection. With $v=\sqrt{v_x^2+v_y^2}$ in still air,

   $$F_{\mathrm{drag},x}^b=-\tfrac12\rho C_dA\,v v_x,\quad F_{\mathrm{drag},y}^b=-\tfrac12\rho C_dA\,v v_y,\quad F_{\mathrm{roll},x}^b=-C_{rr}mg\tanh(v_x/v_{rr}),$$
   $$F_{\mathrm{ext},x}^b=F_{\mathrm{drag},x}^b+F_{\mathrm{roll},x}^b,\quad F_{\mathrm{ext},y}^b=F_{\mathrm{drag},y}^b,\quad M_{\mathrm{ext},z}=0.$$

7. Transform front axle force into body coordinates, aggregate, and compute the Newton–Euler derivative:

   $$F_x^b=F_{xf}^w\cos\delta-F_{yf}^w\sin\delta+F_{xr}^w+F_{\mathrm{ext},x}^b,$$
   $$F_y^b=F_{xf}^w\sin\delta+F_{yf}^w\cos\delta+F_{yr}^w+F_{\mathrm{ext},y}^b,$$
   $$M_z=l_f(F_{xf}^w\sin\delta+F_{yf}^w\cos\delta)-l_rF_{yr}^w,$$
   $$\dot X=v_x\cos\theta-v_y\sin\theta,\quad\dot Y=v_x\sin\theta+v_y\cos\theta,\quad\dot\theta=\omega,$$
   $$\dot v_x=F_x^b/m+\omega v_y,\quad\dot v_y=F_y^b/m-\omega v_x,\quad\dot\omega=M_z/I_z.$$

8. Compute actuator derivatives from the same stage state and held commands:

   $$\delta_* =\operatorname{clip}(u_\delta\delta_{\max},-\delta_{\max},\delta_{\max}),\quad
   \dot\delta=\operatorname{clip}\!\left((\delta_*-\delta)/T_\delta,-\dot\delta_{\max},\dot\delta_{\max}\right),$$
   $$\dot\tau_m=(u_t^{\mathrm{eff}}\tau_{m,\max}-\tau_m)/T_m,\qquad
   \dot\tau_b=(u_b\tau_{b,\max}-\tau_b)/T_b.$$

```mermaid
flowchart LR
    A[State and held command] --> B[Axle velocities and regularized slip]
    B --> C[Actuator torque to drive, brake, and lateral requests]
    C --> D[Independent axle grip projection]
    D --> E[Wheel to body force and yaw aggregation]
    A --> R[Signed drag and rolling resistance]
    R --> E
    E --> F[Newton–Euler and actuator derivatives]
    F --> G[RK4 full-state step]
    G --> H[Boundary diagnostics and explicit stop correction]
```

## 4. Integration, clocks, and stationary behavior

Use fixed-step classical RK4 with $\Delta t=0.005$ s initially. For $f(\mathbf s,\mathbf u)$ as defined above and fixed $\mathbf u_n$ during a step,

$$\mathbf k_1=f(\mathbf s_n,\mathbf u_n),\quad \mathbf k_2=f(\mathbf s_n+\tfrac{\Delta t}{2}\mathbf k_1,\mathbf u_n),\quad
\mathbf k_3=f(\mathbf s_n+\tfrac{\Delta t}{2}\mathbf k_2,\mathbf u_n),\quad \mathbf k_4=f(\mathbf s_n+\Delta t\mathbf k_3,\mathbf u_n),$$
$$\mathbf s_{n+1}^{*}=\mathbf s_n+\tfrac{\Delta t}{6}(\mathbf k_1+2\mathbf k_2+2\mathbf k_3+\mathbf k_4).$$

Only controller ticks at physics boundaries may change $\mathbf u_n$. Rendering samples or interpolates stored physics states without advancing physics; its target is 60 frames/s. Record every applied correction separately from the uncorrected RK4 state $\mathbf s_{n+1}^{*}$.

At exact mechanical rest with $\tau_m=0$, $u_t=0$, and no non-model external load, all mechanical derivatives are zero, even if braking is active and steering changes. **Do not apply a general stationary snap**: small nonzero $v_y$ or $\omega$ may be real motion. A stationary diagnostic may use provisional reporting thresholds $|v_x|,|v_y|<10^{-6}$ m/s and $|\omega|<10^{-6}$ rad/s, but it changes no state. It must report brake activation ($u_b>0$ or $\tau_b>0$), residual motor torque, propulsion request, lateral velocity, yaw rate, and net force/moment.

The only allowed initial post-step correction is a **brake-only straight-line zero crossing**: if $v_{x,n}>0$, $v_{x,n+1}^{*}<0$, $v_{y,n}=\omega_n=\delta_n=0$, $u_t=\tau_{m,n}=0$, braking is active, and the stage force history shows no lateral force or yaw moment, set only $v_{x,n+1}=0$. Log the original and corrected values, timestep, command, and reason. Otherwise retain the computed state, flag reverse motion if $v_x<-10^{-6}$ m/s, and investigate. This correction is provisional and must pass stopping and convergence tests; do not suppress legitimate lateral or rotational motion.

## 5. Interfaces, validation, and acceptance checks

Keep separate pure functions or equivalent logical boundaries for (1) validated model configuration, (2) command and actuator derivatives, (3) axle kinematics and tire requests, (4) per-axle grip projection, (5) external resistance, (6) body force and moment aggregation, (7) full-state derivative, (8) RK4 stepping, and (9) diagnostics and rendering snapshots. The derivative takes state, held command, and immutable parameters; it returns nine derivatives plus optional diagnostic quantities. The stepper returns the new state and a trace of violations/corrections. Rendering consumes snapshots only. These are interface responsibilities, not prescribed module names.

Reject nonfinite values, nonpositive mass/inertia/axle distances/radius/response times/smoothing speeds, invalid friction or resistance coefficients, allocations outside $[0,1]$ or failing each sum-to-one constraint, and commands outside stated ranges. Validate $|\delta|\leq\delta_{\max}$ and nonnegative torque states at step boundaries. Do not normalize invalid commands or clamp physical velocities silently. Treat actuator-bound overshoot in intermediate RK4 states as a numerical failure to diagnose; select a smaller step or a documented integration treatment if needed. Heading may remain unwrapped internally; wrapping for display must not change dynamics. All error reports include time, state, input, parameter set, and failed condition.

The following are **provisional pass criteria**, to be revised with recorded evidence. They are planned tests, not completed results.

| Check | Measurable criterion |
|---|---|
| Frame and sign identities | $\delta=0$ makes wheel/body force axes coincide; positive $\omega$ yields $V_{yf}^b-v_y=\omega l_f$ and $V_{yr}^b-v_y=-\omega l_r$ to numerical roundoff. |
| Static balance and grip | $F_{zf}+F_{zr}=mg$; each $\|\mathbf F_i^w\|\leq\mu_iF_{zi}+10^{-9}$ N; zero request gives zero force; nonzero saturated request retains its direction. |
| Energy and resistance | In smooth cases, finite-difference kinetic-energy change converges to the integrated body-force/yaw power; drag and rolling power are nonpositive to roundoff. |
| Rest and actuation | With zero motion, zero motor torque, no throttle, and no external load, steering and braking commands do not change $X,Y,\theta$ by more than $10^{-9}$ in 2 s; actuator states remain within bounds. |
| Stopping and restart | Define the measured stop as the first time $|v_x|<10^{-3}$ m/s for at least 0.1 s, with $v_y=\omega=0$ in the straight case. Straight brake-only stopping does not reverse after any logged correction; a subsequent throttle command restarts. Any negative speed below $-10^{-6}$ m/s outside the correction case is reported. |
| Numerical stability | All states remain finite in bounded 10 s reference scenarios; reducing $\Delta t$ must not reveal growing oscillations or actuator-bound violations. |
| Step convergence | Run identical commands at 10, 5, and 2.5 ms with controller events on common boundaries. At common times through 2 s, 5 vs 2.5 ms differences should be below 0.005 m position, 0.005 rad heading, 0.02 m/s velocity, and 0.02 rad/s yaw rate; differences should generally decrease from 10 vs 5 ms. For stopping distance, target below 0.01 m. Report failures and switching events. |
| Timing independence | With identical physics/controller schedules, traces at common physics times agree within roundoff at different render rates. |

Record the parameter set, initial state, command schedule, steps, solver, diagnostics, and raw comparison values. The 2.5 ms run is a refinement reference, not an exact solution. Test sensitivity to $v_\varepsilon$, $v_b$, and $v_{rr}$ before accepting low-speed behavior.

## 6. Limits and deferred work

The tire law has linear low-slip stiffness, a radial combined-force cap, and a regularized low-speed angle; it is not a calibrated tire model. It omits wheel rotation, longitudinal slip dynamics, wheelspin/lockup, tire relaxation, load-sensitive stiffness, and static-friction holding. Static axle loads omit acceleration-induced load transfer; $h_{CG}$ is reserved for that later extension. Constant torque limits and first-order actuators omit motor maps, electrical and thermal limits, and brake hardware details. The drag law assumes still air and a single effective $C_dA$ in both planar directions. Reverse driving and crosswind require new validated laws. Revisit these mechanisms only when experiments or hardware data show they matter; do not interpret the hypothetical configuration as a prediction of the physical vehicle.
