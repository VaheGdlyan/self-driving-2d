# Vehicle Physical Model — Force Generation and Actuator Dynamics

## 1. Purpose and modeling boundary

The [vehicle-dynamics foundations](03-vehicle-dynamics.md) define the mechanical state, frame transformations, slip angles, and Newton–Euler equations. This document supplies initial laws for tire forces, road loads, drivetrain force, and actuator response. All axle forces use the wheel frames defined there: $x^w$ points along the wheel and $y^w$ points left. In particular, slip angle is **local velocity direction minus wheel orientation**. These formulations are engineering choices pending formal architecture decisions and experimental verification, not calibrated descriptions of competition hardware.

The model represents equivalent front and rear axles on level ground. Parameters are positive unless stated otherwise; tire forces and normal reactions are in newtons, torque in newton-metres, length in metres, time in seconds, and angles in radians. No numerical parameter values are assigned here.

## 2. Lateral tire force generation

A rolling tire travels at a small angle to its wheel plane when its path curves. Tread elements adhere and deform laterally as they pass through the contact patch, producing a reaction on the tire. As deformation grows, parts of the patch slide and the force ceases to increase proportionally with slip. Near zero slip, cornering stiffness is the positive slope magnitude under this project's sign convention [1]:

$$
C_\alpha=-\left.\frac{dF_y^w}{d\alpha}\right|_{\alpha=0}>0,
\qquad F_{yf,\mathrm{req}}^w=-C_f\alpha_f,\qquad
F_{yr,\mathrm{req}}^w=-C_r\alpha_r.
$$

$C_f$ and $C_r$ are **axle-level** stiffnesses in N/rad, not per-wheel values. Negative slip therefore requests positive lateral force, consistent with Figure 3 of Document 03. The linear relation is local: a physical tire has a near-linear region, a nonlinear transition, and a force limit governed partly by road friction and normal load. Straight-line extrapolation of $-C_i\alpha_i$ at large slip is inadmissible; Section 3 caps the combined requested force.

<p align="center"><img src="../assets/lateral-tire-force-curve.svg" alt="Illustrative lateral tire force versus signed slip angle, with a tangent of negative cornering stiffness at zero, nonlinear transition, and upper and lower saturation" width="720"></p>
<p align="center"><em>Figure 1. Illustrative physical odd-symmetric lateral-force response and its small-slip tangent; the selected linear-request-plus-projection model has a sharper transition. Magnitudes and transition angles are not measured.</em></p>

Understeer means that, as speed or lateral acceleration increases, more steering is required than the low-speed geometric relation predicts; front slip demand is relatively greater after accounting for axle loads and stiffness. Oversteer is the opposite tendency, associated with relatively greater rear slip demand. These are vehicle-level tendencies determined by stiffness, load distribution, drive and brake demand, and operating conditions; neither follows from $C_f$ or $C_r$ alone. Axle saturation can amplify or change the tendency, so a linear prediction does not establish limit-handling behavior.

The initial choice is linear axle stiffness with an explicit force bound. It preserves the chosen slip sign, makes low-slip behavior and force limits inspectable, and needs fewer unmeasured coefficients than a Fiala brush model or an empirical Pacejka Magic Formula fit [2, 3]. It does **not** reproduce the detailed transition, load sensitivity, relaxation, or combined-slip shape of a measured tire. More elaborate laws require relevant tire data and a reason to resolve those effects.

## 3. Tire–road interaction and axle loads

For a rotating wheel of effective radius $r_w$ and angular speed $\Omega$, forward longitudinal slip away from zero speed is

$$
\kappa=\frac{r_w\Omega-V_x^w}{V_x^w},\qquad V_x^w>0.
$$

Positive $\kappa$ indicates driven overspeed; negative $\kappa$ indicates braking underspeed. This is a physical descriptor, **not an evaluated state variable** in the selected model, because wheel angular speed is not evolved. The formula is undefined at zero forward speed and does not justify a zero-speed implementation rule here. A future wheel-rotation model could use slip-based longitudinal force laws [3, 4].

The initial combined-grip approximation is the axle-level friction circle

$$
(F_{xi}^w)^2+(F_{yi}^w)^2\leq(\mu_iF_{zi})^2,\qquad i\in\{f,r\},
$$

with nonnegative normal reaction $F_{zi}$ and effective friction coefficient $\mu_i\geq0$. For requested force vector $\mathbf F_{i,\mathrm{req}}^w$, apply the independent front and rear projections

$$
\lambda_i=\begin{cases}
1,&\|\mathbf F_{i,\mathrm{req}}^w\|=0,\\
\min\!\left(1,\frac{\mu_iF_{zi}}{\|\mathbf F_{i,\mathrm{req}}^w\|}\right),&\text{otherwise},
\end{cases}
\qquad \mathbf F_i^w=\lambda_i\mathbf F_{i,\mathrm{req}}^w.
$$

Proportional scaling preserves the requested force direction and ensures the chosen bound, including when $F_{zi}=0$. It is an allocation rule, not a measured combined-slip tire law: physical tires need not trade longitudinal and lateral force with a circular, direction-preserving boundary. The two axles must not share a single grip budget.

<p align="center"><img src="../assets/tire-friction-circle.svg" alt="Axle wheel-frame friction circle showing a requested combined force outside the limit and a proportionally scaled force on the same radial line at the limit" width="720"></p>
<p align="center"><em>Figure 2. Independent axle-level vector projection onto an illustrative friction limit.</em></p>

On level ground with no aerodynamic lift, static pitch equilibrium gives

$$
F_{zf}^{(0)}=\frac{mgl_r}{L},\qquad F_{zr}^{(0)}=\frac{mgl_f}{L},\qquad
F_{zf}^{(0)}+F_{zr}^{(0)}=mg.
$$

For quasi-static longitudinal acceleration $a_x$ and CG height $h_{CG}$, neglecting pitch dynamics, suspension transients, grade, and aerodynamic pitch moment, the signed rearward load shift is $\Delta F_z=ma_xh_{CG}/L$. Thus $F_{zf}=F_{zf}^{(0)}-\Delta F_z$ and $F_{zr}=F_{zr}^{(0)}+\Delta F_z$: acceleration unloads the front; braking, for $a_x<0$, does the reverse [5]. This relation describes a possible extension, not an additional mechanical degree of freedom. The **initial model uses static loads**. It therefore cannot predict acceleration-dependent grip redistribution.

<p align="center"><img src="../assets/longitudinal-load-transfer.svg" alt="Side-view vehicle free-body diagram with CG height, axle distances, upward normal reactions, forward acceleration transferring load rearward and braking transferring load forward" width="720"></p>
<p align="center"><em>Figure 3. Static reactions and signed quasi-static load transfer on level ground; dimensions and arrows are schematic.</em></p>

## 4. Longitudinal force and road loads

Let actual motor shaft torque $\tau_m\geq0$ pass through positive transmission ratio $G$ and motoring efficiency $0<\eta\leq1$ to an effective wheel radius $r_w>0$. The idealized total requested drive force and brake-force magnitude are

$$
F_{\mathrm{drive}}=\frac{\tau_mG\eta}{r_w},\qquad
F_{\mathrm{brake}}=\frac{\tau_b}{r_w},\qquad \tau_b\geq0.
$$

$\tau_b$ denotes **total effective wheel-side brake torque**, so no additional gear factor applies. Configurable nonnegative fractions $q_{d,f}+q_{d,r}=1$ and $q_{b,f}+q_{b,r}=1$ distribute drive and brake requests. For forward wheel-frame speed $V_{xi}^w\gg v_b$, $F_{xi,\mathrm{req}}^w=q_{d,i}F_{\mathrm{drive}}-q_{b,i}F_{\mathrm{brake}}$ is the limiting form; Document 05 specifies the signed, smoothed brake request used at low speed. Each request is combined with its lateral request before the axle friction projection. The fractions describe equivalent axle allocation; they do not imply that a particular axle is driven or that hardware uses a particular brake balance.

<p align="center"><img src="../assets/drivetrain-force-generation.svg" alt="Motor torque passes through transmission ratio and efficiency to wheel torque and requested traction, then combines with lateral force and is limited by axle grip" width="720"></p>
<p align="center"><em>Figure 4. Torque-to-force approximation and the subsequent grip constraint; distribution and parameters are configurable.</em></p>

On approximately level ground in still air, useful forward-motion resistance magnitudes are [5, 6]

$$
F_{\mathrm{roll}}\approx C_{rr}mg,\qquad
F_{\mathrm{drag}}=\tfrac12\rho C_dA v^2.
$$

$C_{rr}$ is dimensionless, $\rho$ is air density, $C_d$ is dimensionless, and $A$ is reference drag area. The initial level-ground, still-air implementation uses $v=\sqrt{v_x^2+v_y^2}$ and signed body-frame drag $(F_{\mathrm{drag},x}^b,F_{\mathrm{drag},y}^b)=-\tfrac12\rho C_dA\,v(v_x,v_y)$. Document 05 defines signed rolling resistance. These enter the Document 03 balance as external resistance, **once only**, outside axle grip projection; $F_{\mathrm{ext},x}^b=F_{\mathrm{drag},x}^b+F_{\mathrm{roll},x}^b$, $F_{\mathrm{ext},y}^b=F_{\mathrm{drag},y}^b$, and $M_{\mathrm{ext},z}=0$. They must not also be subtracted from axle force requests or represented again as axle losses. Reverse driving and crosswind remain outside the initial operating domain.

Torque-to-force conversion is a low-order approximation: it assumes the commanded wheel torque can be represented as requested contact force before grip saturation. An explicit wheel-rotation model would add wheel inertia, angular speed, torque balance, slip-ratio dynamics, and tire slip-to-force behavior [4]. The approximation is suitable for an initial educational model with no wheel-speed measurements, but cannot predict wheelspin, lockup, anti-lock behavior, or transient torque stored in rotating wheels. A friction cap bounds chassis force without reproducing those mechanisms.

## 5. Actuator states and commands

The control input is $\mathbf u=[u_\delta,u_t,u_b]^{\mathsf T}$, where $u_\delta\in[-1,1]$ is normalized steering request and throttle and braking requests $u_t,u_b\in[0,1]$. Actual steering angle $\delta$, motor torque $\tau_m$, and brake torque $\tau_b$ are states, distinct from commands. Steering target $\delta_{\mathrm{target}}=\operatorname{clip}(u_\delta\delta_{\max},-\delta_{\max},\delta_{\max})$ obeys a first-order, rate-limited response:

$$
\dot\delta=\operatorname{clip}\!\left(
\frac{\delta_{\mathrm{target}}-\delta}{T_\delta},
-\dot\delta_{\max},\dot\delta_{\max}\right),\qquad T_\delta>0.
$$

For positive response times $T_m,T_b$, torque states follow

$$
\dot\tau_m=\frac{u_t^{\mathrm{eff}}\tau_{\max}-\tau_m}{T_m},\qquad
\dot\tau_b=\frac{u_b\tau_{b,\max}-\tau_b}{T_b}.
$$

The effective throttle is $u_t^{\mathrm{eff}}=0$ whenever braking is requested and $u_t$ otherwise: braking has command priority. This cancels new drive demand but does not instantaneously erase residual $\tau_m$; nor does release instantly remove $\tau_b$. Consequently, simultaneous actual drive and brake torques can occur during transitions and should remain visible in the force request rather than being silently discarded. A later safety policy may require a stronger interlock. Initial values and limits must keep torque states nonnegative; the continuous responses preserve nonnegativity for nonnegative initial states and targets.

<p align="center"><img src="../assets/actuator-step-response.svg" alt="Illustrative steering target step with exponential first-order response and a distinct initially straight rate-limited response converging to the target" width="720"></p>
<p align="center"><em>Figure 5. Illustrative steering step responses; no time constants, rate limits, or hardware values are fitted.</em></p>

Constant $\tau_{\max}$ is an initial torque ceiling, not a full motor map. Real motor torque can depend on rotational speed, voltage, current, temperature, and power; a power limit implies decreasing available torque as speed rises. Therefore $F_{\mathrm{drive}}$ above should not be interpreted as speed-independent hardware performance. Introducing a torque–speed envelope requires measured or specified motor and gearing data.

Appending the actuator states to Document 03 gives the nine-dimensional state

$$
\mathbf s_a=[X,Y,\theta,v_x,v_y,\omega,\delta,\tau_m,\tau_b]^{\mathsf T},
\qquad \mathbf u=[u_\delta,u_t,u_b]^{\mathsf T}.
$$

The first six derivatives retain Document 03's equations after the forces here are aggregated in body coordinates. This augmentation does not add wheel rotation or suspension states.

## 6. Decisions, checks, and limitations

| Initial formulation | Alternative and reason for deferral |
|---|---|
| Linear axle cornering stiffness plus combined-force projection | Fiala and Pacejka forms require more tire characterization; the simple law exposes small-slip behavior and limits. |
| Static axle normal loads | Quasi-static transfer needs CG height and operating assumptions; pitch transients need further states. |
| Torque-to-contact-force request | Wheel rotational dynamics require inertia, speed, and slip-to-force parameters. |
| First-order torque response and rate-limited steering | Detailed motor, brake, and steering mechanisms depend on hardware data. |

The force and moment balances and static load equilibrium are mechanical laws under their stated assumptions. Linear stiffness, a circular grip envelope, proportional projection, constant road-load coefficients, and first-order actuator response are **modeling approximations**. Unmeasured quantities include $C_f,C_r,\mu_i,m,I_z,l_f,l_r,h_{CG},r_w,G,\eta,C_{rr},C_dA$, torque limits, response times, and steering limits. Their plausible values and uncertainty must be established before quantitative predictions or hardware claims.

Analytical criteria for future software verification are: zero slip yields zero requested lateral force; the projected force never exceeds $\mu_iF_{zi}$; projection preserves direction when the request is nonzero; static loads sum to $mg$; positive $a_x$ reduces front load in the optional transfer relation; zero torque gives zero requested drive or brake force; and actuator states approach constant admissible targets without exceeding steering-rate limits. These are not completed simulation tests. Numerical integration, low-speed regularization, and stationary handling belong to Document 05.

## References

1. MathWorks. “Bicycle Model.” https://www.mathworks.com/help/vdynblks/ref/bicyclemodel.html
2. MathWorks. “Fiala Wheel 2DOF.” https://www.mathworks.com/help/vdynblks/ref/fialawheel2dof.html
3. MathWorks. “Combined Slip Wheel 2DOF.” https://www.mathworks.com/help/vdynblks/ref/combinedslipwheel2dof.html
4. MathWorks. “Longitudinal Wheel.” https://www.mathworks.com/help/autoblks/ref/longitudinalwheel.html
5. MathWorks. “Vehicle Body 1DOF Longitudinal.” https://www.mathworks.com/help/autoblks/ref/vehiclebody1doflongitudinal.html
6. MathWorks. “Longitudinal Vehicle.” https://www.mathworks.com/help/sdl/ref/longitudinalvehicle.html
