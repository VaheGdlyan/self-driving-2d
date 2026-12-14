# Numerical Dynamics — Integration and Simulation Stability

## 1. Purpose and numerical boundary

The [mechanical equations](03-vehicle-dynamics.md) and [physical force and actuator model](04-vehicle-physical-model.md) define a nine-dimensional state $\mathbf s=[X,Y,\theta,v_x,v_y,\omega,\delta,\tau_m,\tau_b]^{\mathsf T}$ and control $\mathbf u=[u_\delta,u_t,u_b]^{\mathsf T}$. Their continuous-time form is

$$
\dot{\mathbf s}=f(\mathbf s,\mathbf u,\mathbf p),
$$

where $\mathbf p$ contains fixed model parameters. This document specifies initial numerical choices and future checks; it does not claim an implementation or measured stability. The signed slip convention, wheel-to-body transformations, combined-grip limits, and actuator states remain those of Documents 03 and 04.

## 2. Integration of coupled dynamics

For timestep $\Delta t>0$, forward Euler uses one derivative evaluation [1]:

$$
\mathbf s_{n+1}=\mathbf s_n+\Delta t f(\mathbf s_n,\mathbf u_n,\mathbf p).
$$

Classical fourth-order Runge–Kutta (RK4) evaluates four coupled slopes while holding the controller output $\mathbf u_n$ constant within the physics step [1]:

$$
\begin{aligned}
\mathbf k_1&=f(\mathbf s_n,\mathbf u_n,\mathbf p),\\
\mathbf k_2&=f(\mathbf s_n+\tfrac{\Delta t}{2}\mathbf k_1,\mathbf u_n,\mathbf p),\\
\mathbf k_3&=f(\mathbf s_n+\tfrac{\Delta t}{2}\mathbf k_2,\mathbf u_n,\mathbf p),\\
\mathbf k_4&=f(\mathbf s_n+\Delta t\mathbf k_3,\mathbf u_n,\mathbf p),\\
\mathbf s_{n+1}&=\mathbf s_n+\tfrac{\Delta t}{6}(\mathbf k_1+2\mathbf k_2+2\mathbf k_3+\mathbf k_4).
\end{aligned}
$$

Every $f$ evaluation must recompute axle velocities, wheel-frame slip, tire requests and grip projection, road loads, force and moment aggregation, and actuator derivatives from that intermediate **full state**. Reusing start-of-step forces in later stages would no longer be RK4 for the coupled system. If a controller update occurs at a step boundary, the new input applies from that boundary; no RK stage straddles an input change.

For sufficiently smooth dynamics, Euler has global error $O(\Delta t)$ and RK4 $O(\Delta t^4)$, at approximately one versus four right-hand-side evaluations per step. Switching rules, clipping, and nonsmooth force laws can reduce observed order. RK4 is the initial integrator because accuracy at a modest fixed step is valuable for coupled yaw and actuator motion. Euler remains a transparent analytical and debugging reference, not the expected production integrator. Neither explicit method is unconditionally stable.

<p align="center"><img src="../assets/numerical-integration-comparison.svg" alt="Exact, forward Euler and classical RK4 trajectories for x dot equals minus x, initial x equals one, using half-second steps over two seconds" width="720"></p>
<p align="center"><em>Figure 1. Exact and discrete solutions of the defined test equation; the plotted RK4 points use its fourth-degree amplification polynomial.</em></p>

## 3. Physical and numerical stability

The scalar relaxation equation $\dot v=-\lambda v$, $\lambda>0$, has physical solution $v(t)=v_0e^{-\lambda t}$, which decays. Euler instead gives

$$
v_{n+1}=v_n-\lambda\Delta t\,v_n=(1-\lambda\Delta t)v_n.
$$

Thus its amplification factor is $1-\lambda\Delta t$. The discrete sequence decays only when $|1-\lambda\Delta t|<1$, equivalently $0<\lambda\Delta t<2$; for $1<\lambda\Delta t<2$ it alternates sign while decaying. At or beyond the boundary it fails to decay despite the stable physical system. This separates a numerical instability from genuine vehicle instability: repeated runs with smaller timesteps and consistent forces should help distinguish them. RK4 has a wider but still finite stability region; higher order is no guarantee against a stiff actuator or tire response. If validation shows that explicit steps must become impractically small, investigate an implicit formulation and its cost rather than masking divergence by arbitrary clamps [2, 3].

## 4. Low-speed slip treatment

Document 03's unregularized wheel-frame angle $\operatorname{atan2}(V_y^w,V_x^w)$ is undefined when both components vanish. Near that point, small velocity errors can cause large changes in direction and therefore in the linear tire-force request. A switch to a kinematic bicycle avoids slip evaluation but creates a second motion law and a transition to reconcile. An implicit low-speed discretization can improve numerical stability, as Ge et al. demonstrate for a particular dynamic bicycle formulation [3], but it requires solving coupled equations. The initial choice retains **one force-based dynamic bicycle model** with an explicit, testable regularization:

$$
\alpha_{\mathrm{reg}}=
\operatorname{atan2}\!\left(V_y^w,\sqrt{(V_x^w)^2+v_\varepsilon^2}\right),
\qquad v_\varepsilon>0.
$$

The denominator is positive. At complete rest, $V_x^w=V_y^w=0$ gives zero angle and zero lateral request; for forward speed much larger than $v_\varepsilon$, it approaches the ordinary angle. For nonzero lateral velocity at vanishing longitudinal speed, however, the result depends strongly on $v_\varepsilon$. The square root also erases the sign of reverse longitudinal velocity, so this formula does not describe reverse tire slip. The initial operating domain is forward driving, stopping, and restarting; reverse driving is unsupported and unexpected reverse motion must be reported rather than silently clipped. This is an **unvalidated approximation**, not an exact tire law or a complete standstill solution. Parameter choice must be sensitivity-tested against both low-speed stability and distortion at ordinary speed.

<p align="center"><img src="../assets/low-speed-slip-regularization.svg" alt="Original and regularized wheel-frame slip angles versus forward wheel velocity for fixed lateral velocity 0.2 metres per second and regularization speed 0.5 metres per second" width="720"></p>
<p align="center"><em>Figure 2. Illustrative forward-speed comparison at fixed lateral velocity 0.2 m/s and $v_\varepsilon=0.5$ m/s; the true zero-velocity singularity has both components zero.</em></p>

## 5. Starting, stopping, and restarting

Document 04's total effective wheel-side brake torque needs a direction near zero wheel speed. For axle allocation $q_{b,i}\tau_b$ and smoothing speed $v_b>0$, use

$$
F_{\mathrm{brake},xi}^w=-\frac{q_{b,i}\tau_b}{r_w}\tanh\!\left(\frac{V_{xi}^w}{v_b}\right),\qquad i\in\{f,r\}.
$$

Brake power $F_{\mathrm{brake},xi}^wV_{xi}^w$ is nonpositive; the force smoothly vanishes at zero local wheel speed and opposes either travel direction. Combine this signed brake term with each axle's drive request and lateral request before its friction projection. A consistent body-frame rolling-resistance approximation is $F_{\mathrm{roll},x}^b=-C_{rr}mg\tanh(v_x/v_{rr})$ for $v_{rr}>0$, applied once as external resistance as in Document 04. Its power is likewise nonpositive. These smoothed forces provide damping, **not physical static-friction holding** against a slope or external disturbance.

<p align="center"><img src="../assets/smooth-braking-force.svg" alt="Odd signed braking force opposite wheel velocity, approaching positive saturation for reverse motion and negative saturation for forward motion, with zero force at zero speed" width="720"></p>
<p align="center"><em>Figure 3. Illustrative normalized braking law with $v_b=0.5$ m/s and a single axle receiving all brake torque ($q_{b,i}=1$); force opposes longitudinal wheel motion. The reverse-speed half illustrates the odd mathematical law, not a supported reverse-driving mode.</em></p>

A finite step can cross zero velocity even when continuous braking would stop without reversal. The [implementation specification](../engineering/vehicle-model-specification.md) permits only an explicit, logged brake-only straight-line zero-crossing correction after integration. Otherwise unexpected reverse motion is reported. There is no general stationary snap: inspect $|v_x|$, $|v_y|$, $|\omega|$, brake activation, residual motor torque, propulsion commands, and net forces and moment without suppressing genuine lateral or rotational motion. Steering may continue changing at exact standstill without translating or yawing the chassis. Diagnostic tolerances are not a physical static-friction model.

## 6. Simulation clock and verification plan

Physics uses a fixed timestep independent of drawing and controller updates. The initial **hypothesis**, not a validated setting, is $\Delta t=5$ ms (200 Hz); rendering targets 60 frames/s, and controller frequency remains configurable. The most recent control input is held between controller ticks. At 60 frames/s, render instants generally do not coincide with 5 ms physics boundaries; visualization samples or interpolates state without advancing physics by render time. This prevents frame-rate variation from changing the physical timestep.

<p align="center"><img src="../assets/simulation-timing.svg" alt="Independent illustrative timelines showing physics every five milliseconds, controller updates every twenty milliseconds with held input, and rendering about every sixteen point seven milliseconds" width="720"></p>
<p align="center"><em>Figure 4. Illustrative 5 ms physics, 20 ms controller, and 60 frames/s rendering schedules over 40 ms.</em></p>

Planned convergence experiments will repeat identical scenarios at 10, 5, and 2.5 ms, comparing position, heading, velocity, yaw rate, stopping distance, and grip-bound violations at common physical times. Agreement between adjacent resolutions supports a timestep choice but does not prove physical validity; the 2.5 ms trajectory is a comparison reference, not an exact solution.

| Planned test | Acceptance criterion to evaluate |
|---|---|
| Stationary and steering | From rest without propulsion or external load, steering changes $\delta$ but does not change $X,Y,\theta$. |
| Known-force acceleration and braking | Initial straight-line acceleration equals applied force divided by mass; braking power is nonpositive and braking alone causes no reversal. |
| Steady cornering | At prescribed speed $v$ and radius $R$, inward net force approaches $mv^2/R$ with balanced yaw moment. |
| Combined grip | Each axle force stays within its own $\mu_iF_{zi}$ bound and projection preserves request direction. |
| Start–stop–restart | A bounded command sequence stops and restarts without spurious yaw or nonfinite states. |
| Energy and finiteness | All states remain finite; the discrete energy change approaches the Document 03 power integral as $\Delta t$ decreases in smooth cases. |
| Timing independence | Identical physics and controller schedules yield equivalent traces at different rendering rates; timestep differences shrink under refinement. |

Record parameters, initial states, commands, timestep, controller rate, and residuals for each test. These are proposed criteria, not completed simulation experiments.

RK4, wheel-frame slip regularization, smooth dissipative stopping forces, and a fixed physics clock are the initial numerical mechanisms. The implementation specification assigns hypothetical starting values to $v_\varepsilon$, $v_b$, $v_{rr}$, diagnostic tolerances, and controller frequency; none are validated. Failed convergence, severe stiffness, distorted low-speed behavior, or nonphysical stopping would require revisiting the regularization, step size, stationary rule, or integration method.

## References

1. Duarte, J. “Lecture 03: Numerical Integration Methods.” UC San Diego, PHYS 141/241: Computational Physics I. https://jduarte.physics.ucsd.edu/phys141/lectures/03_Numerical_Methods.html
2. SciPy. “scipy.integrate.solve_ivp.” https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html
3. Ge, Q., Li, S. E., Sun, Q., and Zheng, S. “Numerically Stable Dynamic Bicycle Model for Discrete-time Control.” arXiv:2011.09612, 2020. https://arxiv.org/abs/2011.09612
