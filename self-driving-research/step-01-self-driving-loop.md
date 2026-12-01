## Self-Driving Car — Closed-Loop Diagram

![Hand-drawn self-driving car closed-loop diagram](assets/self-driving-loop.jpg)

*Figure 1. Hand-drawn illustration of the Sense → Perceive → Plan → Act cycle, showing how the vehicle's actions change its surroundings and generate new sensor measurements.*


## Human Driver vs. Self-Driving Car

| Step | What a human driver uses | What a self-driving car uses | What goes in → what comes out |
|---|---|---|---|
| Sense | Vision, hearing, smell, touch, and bodily motion senses (what body feels while accelerating or crossing different plastforms). | Cameras, LiDAR, radar, GPS/GNSS receivers, microphones, ultrasonic sensors, IMUs, and wheel-speed sensors/encoders. |Physical signals from the environment and vehicle → sensor measurements and raw data. [1] [2]|
| Perceive | Brain-based sensory processing, pattern recognition, attention, and memory. |Neural networks, computer-vision algorithms, sensor fusion, and object-tracking algorithms. |Sensor measurements and raw data → detected objects, estimated positions, and environmental information. [1] [2]|
| Plan |Memory, reasoning, imagination, and decision-making abilities. | Search and optimization algorithms, cost functions, learned models, and rule-based decision logic.|Perceived environment, vehicle state, and driving goals → selected behavior and planned trajectory. [1] [2]|
| Act |Touching abilities, coordinated hand and foot movements, and manual vehicle controls.|Electronic control units, steering and braking actuators, and electronically controlled propulsion. |Planned trajectory and control targets → actuator commands and changes in vehicle motion. [1]|


## Analytical Questions

### 1. What happens if the perception system mistakes a shadow for an obstacle?

If the system mistakenly identifies a shadow as an obstacle, it may influence planning and cause unnecessary braking or other potentially unsafe actions. Additional measurements from LiDAR and radar, together with repeated observations, may help distinguish the shadow from a physical obstacle. [2]

### 2. What happens if the self-driving loop runs only twice per second?

At 60 km/h, a vehicle travels approximately 8.3 meters between consecutive updates when the loop runs twice per second (calculated from speed × 0.5 seconds). This delay may prevent the system from responding quickly enough to unexpected changes in the environment, especially at higher speeds.

### 3. Which of the four stages is the hardest, and why?

I consider planning the hardest stage because the vehicle must balance its long-term destination with continuously changing road conditions. New information from the feedback loop may require real-time adjustments to its decisions while maintaining safety. 

### AI Assistance

AI was used for conceptual tutoring and wording refinement. The research reasoning and hand-drawn diagram were developed independently by hand. In the final documentation pass, AI was asked to check sources for the loop; it identified the NHTSA architecture description and Waymo's explanation of perception and planning.

## References

- [NHTSA, Report to Congress: Automated Vehicles, component and subsystem testing][1]
- [Waymo, The Waymo Driver][2]

[1]: https://www.nhtsa.gov/sites/nhtsa.gov/files/2023-06/Automated-Vehicles-Report-to-Congress-06302023.pdf "NHTSA, Report to Congress: Automated Vehicles, component and subsystem testing"
[2]: https://waymo.com/waymo-driver/ "Waymo, The Waymo Driver"
