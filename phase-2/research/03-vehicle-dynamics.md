# Vehicle Dynamics — Mathematical Foundations

## 1. Purpose and scope

The [V1 assessment](01-v1-system-assessment.md) identifies the limits of frame-based motion; the [Phase II objectives](02-v2-system-objectives.md) select a force-based dynamic bicycle model. This document establishes that model's mathematical foundations, following standard rigid-body frame methods [1] and the Newton–Euler structure used in vehicle dynamics [2]. It derives relationships among geometry, velocity, force, moment, and motion. It does **not** calibrate tire or actuator behavior or assign competition-hardware parameters.

The mechanical assumptions are planar rigid-body motion with three degrees of freedom (longitudinal, lateral, yaw); a single-track representation of the front and rear axles; constant mass $m>0$ and yaw inertia $I_z>0$; front-wheel steering and an unsteered rear axle. SI units and radians are used internally. Roll, pitch, suspension, and wheel-spin dynamics are not explicit in this formulation.

## 2. Vehicle geometry and reference frames

The fixed inertial world frame $W$ has coordinates $(X,Y)$. The body frame $b$ originates at the center of mass (CG), with $x$ forward, $y$ left, and $z$ upward. Each wheel frame $w$ has its longitudinal axis aligned with its wheel. Heading $\theta$ is the body orientation in $W$; actual front-wheel steering $\delta$ is measured from body $x$ to front-wheel $x$. Yaw rate is $\omega=\dot\theta$. The CG velocity components in $b$ are $(v_x,v_y)$. Positive axle distances are $l_f$ ahead of the CG and $l_r$ behind it, giving wheelbase $L=l_f+l_r$. Positive yaw and steering are counterclockwise viewed from above.

<p align="center"><img src="../assets/vehicle-geometry-frames.svg" alt="Top-view single-track vehicle with world, body and front-wheel axes, counterclockwise heading and steering, and axle distances" width="720"></p>
<p align="center"><em>Figure 1. Geometry and right-handed planar frame conventions; lengths are schematic.</em></p>

## 3. Coordinate transformations and pose kinematics

For planar vectors,

$$
R(\phi)=\begin{bmatrix}\cos\phi&-\sin\phi\\\sin\phi&\cos\phi\end{bmatrix},\qquad
R^{-1}(\phi)=R^{\mathsf T}(\phi)=R(-\phi).
$$

Thus $\mathbf v^W=R(\theta)\mathbf v^b$, $\mathbf v^b=R^{\mathsf T}(\theta)\mathbf v^W$, and a front tire force transforms as $\mathbf F_f^b=R(\delta)\mathbf F_f^w$. These rotate vector components; transforming a point additionally translates by the frame-origin position [1]. The CG pose evolves according to

$$
\dot X=v_x\cos\theta-v_y\sin\theta,\qquad
\dot Y=v_x\sin\theta+v_y\cos\theta,\qquad
\dot\theta=\omega.
$$

## 4. Rigid-body axle velocities and slip angles

For a point $P$ fixed to the chassis, $\mathbf v_P=\mathbf v_{CG}+\boldsymbol\omega\times\mathbf r_P$, with $\boldsymbol\omega=(0,0,\omega)$. Substituting $\mathbf r_f=(l_f,0,0)$ and $\mathbf r_r=(-l_r,0,0)$ gives

$$
\mathbf v_f^b=(v_x,\,v_y+\omega l_f),\qquad
\mathbf v_r^b=(v_x,\,v_y-\omega l_r).
$$

<p align="center"><img src="../assets/rigid-body-axle-velocities.svg" alt="CG and axle velocity vectors for positive forward and lateral speed and counterclockwise yaw, with front and rear lateral components 0.552 and minus 0.088 metres per second" width="720"></p>
<p align="center"><em>Figure 2. Axle velocities for forward speed 4 m/s, leftward speed 0.2 m/s, yaw rate 0.8 rad/s, front distance 0.44 m, and rear distance 0.36 m. Velocity arrows use a separate scale from chassis dimensions.</em></p>

CG sideslip is $\beta=\operatorname{atan2}(v_y,v_x)$; it is distinct from each tire's local slip angle. Here **slip angle equals local velocity direction minus wheel orientation**. For ordinary forward rolling,

$$
\alpha_f=\operatorname{atan2}(v_y+\omega l_f,v_x)-\delta,\qquad
\alpha_r=\operatorname{atan2}(v_y-\omega l_r,v_x).
$$

Equivalently, $\mathbf v_f^w=R^{\mathsf T}(\delta)\mathbf v_f^b$ and $\mathbf v_r^w=\mathbf v_r^b$; then $\alpha_i=\operatorname{atan2}(V_{yi}^w,V_{xi}^w)$, wrapped to $[-\pi,\pi)$, for nonzero local velocity. This wheel-frame interface supports later low-speed regularization. At zero local velocity, unregularized slip direction is undefined; numerical treatment is outside this document. Reference [2] uses the opposite slip-angle sign, so its tire law cannot be transferred without reconciling conventions.

<p align="center"><img src="../assets/tire-slip-force-geometry.svg" alt="Steered wheel with velocity clockwise of wheel heading, negative slip angle, and positive wheel-lateral force perpendicular to wheel longitudinal axis" width="720"></p>
<p align="center"><em>Figure 3. Negative slip angle and positive wheel-lateral force under the stated convention.</em></p>

## 5. Acceleration in rotating coordinates

Writing physical velocity as $\mathbf v=v_x\mathbf e_x+v_y\mathbf e_y$ in body basis vectors, $\dot{\mathbf e}_x=\omega\mathbf e_y$ and $\dot{\mathbf e}_y=-\omega\mathbf e_x$. The product rule yields

$$
\mathbf a=(\dot v_x-\omega v_y)\mathbf e_x+(\dot v_y+\omega v_x)\mathbf e_y,
\qquad a_x=\dot v_x-\omega v_y,\quad a_y=\dot v_y+\omega v_x.
$$

Here $a_x,a_y$ are physical acceleration components, whereas $\dot v_x,\dot v_y$ differentiate components in a rotating frame. The $\omega$ terms are coordinate transport, not additional applied forces.

## 6. Mass properties and yaw inertia

For component masses $m_i$ at positions $\mathbf r_i$, the center of mass is $\mathbf r_{CM}=\sum_i m_i\mathbf r_i/\sum_i m_i$. About the CG yaw axis, $I_z=\sum_i m_i d_i^2$, where $d_i$ is perpendicular distance to that axis; continuously, $I_z=\int(x^2+y^2)\,dm$. The squared-distance dependence follows from tangential acceleration $a_t=d\dot\omega$, force $F_t=ma_t$, and moment $M_z=dF_t=md^2\dot\omega$ for a mass element.

For a component displaced by $d$ from a parallel CG axis, $I=I_{CM}+md^2$. A uniform rectangular component of sides $a,b$ has central yaw inertia $I_{CM}=m(a^2+b^2)/12$. Real components therefore contribute both intrinsic inertia and inertia from displacement relative to the vehicle CG. These relations define estimation methods, not actual hardware values.

## 7. Force and moment aggregation

Let $F_{xf}^w,F_{yf}^w$ and $F_{xr}^w,F_{yr}^w$ be equivalent axle forces resolved in their wheel frames. The rear wheel axes coincide with body axes. Without a small-angle approximation,

$$
\begin{aligned}
F_x^b&=F_{xf}^w\cos\delta-F_{yf}^w\sin\delta+F_{xr}^w+F_{\mathrm{ext},x}^b,\\
F_y^b&=F_{xf}^w\sin\delta+F_{yf}^w\cos\delta+F_{yr}^w+F_{\mathrm{ext},y}^b.
\end{aligned}
$$

The planar cross product gives $M_z=r_xF_y-r_yF_x$. Since both equivalent axles lie on body $x$,

$$
M_z=l_f(F_{xf}^w\sin\delta+F_{yf}^w\cos\delta)-l_rF_{yr}^w+M_{\mathrm{ext},z}.
$$

The steered front longitudinal force contributes to yaw. External terms represent forces and moments **not already included** in equivalent axle forces, avoiding double counting; their laws remain to be specified.

## 8. Newton–Euler governing equations

Newton's law $\sum\mathbf F_{\mathrm{ext}}=m\mathbf a_{CM}$ and the rotating-frame acceleration above give $m(\dot v_x-\omega v_y)=F_x^b$ and $m(\dot v_y+\omega v_x)=F_y^b$. Euler's law is $\sum M_z=\dot H_z$, with $H_z=I_z\omega$. Constant $I_z$ therefore gives $M_z=I_z\dot\omega$ [2]. The governing mechanical equations are

$$
\dot v_x=\frac{F_x^b}{m}+\omega v_y,\qquad
\dot v_y=\frac{F_y^b}{m}-\omega v_x,\qquad
\dot\omega=\frac{M_z}{I_z}.
$$

With state $\mathbf s=[X,Y,\theta,v_x,v_y,\omega]^{\mathsf T}$, the complete mechanical derivative is

$$
\dot{\mathbf s}=\begin{bmatrix}
v_x\cos\theta-v_y\sin\theta\\
v_x\sin\theta+v_y\cos\theta\\
\omega\\ F_x^b/m+\omega v_y\\ F_y^b/m-\omega v_x\\ M_z/I_z
\end{bmatrix}.
$$

This is the mechanical subsystem, not the future actuator-augmented model. Physical force-generation laws are required before these equations form a closed predictive vehicle model.

<p align="center"><img src="../assets/newton-euler-dynamics.svg" alt="Flow from tire forces through body-frame aggregation and Newton–Euler equations to mechanical state derivatives and continuous state evolution, with numerical integration identified as a separate later step" width="720"></p>
<p align="center"><em>Figure 4. Continuous-time mechanical dynamics and the separate numerical-integration boundary.</em></p>

## 9. Mathematical verification and limitations

The following are analytical identities and **future software verification criteria**, not completed simulation experiments.

| Condition | Required consequence |
|---|---|
| Zero net external force | Constant world-frame CG velocity, even if body velocity components change. |
| Zero net yaw moment | Constant yaw rate. |
| Zero yaw rate | Rotating-frame acceleration corrections vanish. |
| Zero front steering | Front wheel and body force axes coincide. |
| Balanced yaw moments | Lateral acceleration can remain nonzero. |
| Doubled $I_z$ at fixed net moment | Angular acceleration is halved. |
| Steady circular motion at speed $v$ and radius $R$ | Inward net force has magnitude $mv^2/R$. |

Planar kinetic energy and its power balance provide another consistency check:

$$
E=\tfrac12m(v_x^2+v_y^2)+\tfrac12I_z\omega^2,\qquad
\frac{dE}{dt}=v_xF_x^b+v_yF_y^b+\omega M_z.
$$

The coordinate-transport terms cancel in $dE/dt$. These mathematical checks do not establish physical accuracy. Remaining dependencies are tire-force laws, drivetrain and actuator models, numerical integration, low-speed treatment, and experimental validation; subsequent approved research documents address them.

Dimensional consistency supplies a basic implementation check: force divided by mass and yaw rate times speed each have units of acceleration; moment divided by yaw inertia has units of angular acceleration. The pose derivatives have units of metres per second and radians per second. Such checks can detect unit or scaling errors but cannot determine whether chosen force laws describe a physical vehicle.

## References

1. Lynch, K. M., and Park, F. C. *Modern Robotics: Mechanics, Planning, and Control*. Cambridge University Press, 2017. Chapter 3, “Rigid-Body Motions.” https://modernrobotics.northwestern.edu/chapters/chapter3/
2. MathWorks. “Modeling a Vehicle Dynamics System.” https://www.mathworks.com/help/ident/ug/modeling-a-vehicle-dynamics-system.html
