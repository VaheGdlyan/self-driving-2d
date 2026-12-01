# Step 2 — Sensors: How a Car Sees

## Sensor Comparison

| Sensor | What it measures | How it works (one sentence) | Typical range | Strong at | Fooled or blinded by | Rough price |
|---|---|---|---|---|---|---|
| Camera | Incoming light intensity and color information. | A lens focuses light onto an image sensor, which converts incoming photons into electrical signals and then digital pixel values. | Variable; nearby to hundreds of meters, depending on the camera and conditions. | Detailed visual information: colors, textures, traffic signs, and road markings. | Poor lighting, glare, fog, heavy rain, snow, and obstructed lenses. [1] [2] [13] | Cheap |
| Radar | Object distance, relative radial velocity, and direction. | Antennas transmit radio waves and receive reflections, which are processed to estimate distance, radial velocity, and direction. | Variable; short-range to approximately 300 m or more. | Long-range detection, radial velocity measurement, and operation in poor visibility. | Weak reflections, multipath, radar interference, and limited resolution. [3] [4] [14] | Medium |
| LiDAR | Distances to surrounding surfaces, used to construct 3D point clouds. | Emits laser light, measures reflection return times, and combines distances with beam directions to construct 3D point clouds. | Variable; up to approximately 200–300 m for some long-range automotive models. | Accurate distance measurement and detailed 3D mapping of objects and road geometry. | Fog, heavy rain, snow, low-reflectivity or transparent surfaces, and sensor obstruction. [2] [5] [15] | Expensive |
| Ultrasonic | Distance to nearby objects, calculated from sound-wave echo travel time. | A piezoelectric transducer emits ultrasonic waves, detects returning echoes, and uses their travel time to calculate distance. | Approximately 0.1–5 m. | Short-range obstacle detection, parking assistance, and low-speed maneuvering. | Angled or sound-absorbing surfaces, temperature changes, weak echoes, and near-field blind zones. [6] [7] | Cheap |
| GPS/GNSS | Satellite signal timing (pseudoranges), used to estimate geographic position. | Uses radio signals from multiple satellites to calculate pseudoranges and estimate position and receiver clock offset. | Global coverage; not an obstacle-ranging sensor. | Global positioning, navigation, and geographic localization. | Tunnels, tall buildings, multipath reflections, atmospheric delays, and radio interference. [8] [9] | Cheap |
| IMU (accelerometer + gyroscope) | Specific force and angular velocity along and around three axes. | A MEMS accelerometer senses suspended-mass displacement, while a vibrating MEMS gyroscope uses the Coriolis effect to measure rotation. | Not distance-based; sensor-specific acceleration and rotation limits. | Continuous, rapid motion tracking without external signals, including during GNSS outages. | Sensor bias, noise, vibrations, temperature changes, and accumulated drift. [10] [11] [16] | Cheap |

The price labels are qualitative, relative estimates; they are not verified purchase prices and depend on sensor model, integration, and production volume.


## Sensor Placement on a Real Autonomous Vehicle

![Autonomous vehicle with labeled sensors](assets/real-self-driving-car.png)

The sensors are positioned to support different driving tasks:

- **Camera:** Mounted high to provide a clear view of the surroundings.
- **LiDAR:** Roof-mounted for wide coverage and 3D distance measurements.
- **Radar:** Mounted at the front to detect objects and their relative motion.
- **GPS/GNSS:** The antenna is roof-mounted for better satellite signal reception, while the receiver is inside the vehicle.
- **IMU:** Located inside the vehicle to measure acceleration and rotation.

**Ultrasonic sensors** are commonly mounted near vehicle bumpers for short-range obstacle detection, but they are not identified in this photograph.

The GNSS receiver and IMU are labeled by their locations; their internal components are not visible in the image. The photograph also identifies a 4G/LTE modem, which supports communication rather than directly sensing the environment.

**Image source:** Tyler Reid, Xona Space Systems, *A New Space Approach to Commercial LEO PNT*, Alberta Institute of Navigation Lecture Series, slide 54.

**Source:** https://alberta.ion.org/wp-content/uploads/2021/11/20211215-ION-AB-Xona.pdf


## Camera-Only vs. Camera, LiDAR, and Radar: Which Approach Is Better?

The camera-only approach offers a simpler and cheaper hardware system. Cameras capture detailed information about the environment, including colors, road markings, traffic signs, and surrounding objects. This approach is similar to how humans mainly use vision while driving. However, cameras have limitations in bad weather and poor lighting. They also need advanced software to estimate distances and understand the environment. Therefore, simpler hardware does not always mean simpler software. [1] [12]

On the other hand, combining cameras, LiDAR, and radar allows the vehicle to sense the environment in different ways. Cameras provide visual details, LiDAR measures distances and creates 3D maps, while radar detects objects and their relative speed, even in poor visibility. Combining these measurements can improve the vehicle's understanding of its surroundings, especially when one sensor becomes unreliable. However, this approach requires more expensive equipment, stronger computing systems, and complex software to combine and check the measurements. [2]

**In my opinion, combining different sensors is the better approach** because the additional information and reliability are worth the higher cost and complexity. Waymo is a strong real-world example of this approach. Its Level 4 robotaxis had completed 271.3 million fully driverless miles through June 2026, according to [Waymo's safety dashboard](https://waymo.com/safety/impact/). This shows that the combined-sensor approach can work successfully in real driving conditions, although it does not guarantee complete safety or prove that camera-only systems cannot succeed.

**Source:** [Waymo — Safety Impact](https://waymo.com/safety/impact/) 


## Simulated Sensor vs. Real-World Sensor

The simulated sensor is most similar to a camera because both use visual information to detect colors and road markings. However, a real camera captures images that require further processing, while our simulated sensor directly checks the color of the floor ahead.

## AI Assistance

In the final documentation pass, AI was asked to locate and verify sources for the sensor table and sensing-architecture comparison. It identified manufacturer specifications for model-dependent ranges and highlighted that the table's price labels are qualitative estimates, not verified purchase prices.

## References

- [Sony Semiconductor Solutions, Common Technology of Image Sensors][1]
- [Waymo, The Waymo Driver][2]
- [Texas Instruments, Automotive mmWave Radar Sensors][3]
- [Bosch Mobility, Sense: Reliable Sensor Technology for Automated Driving][4]
- [Ouster, VLS-128 Lidar Sensor Specifications][5]
- [Bosch Mobility, Ultrasonic Sensor][6]
- [Texas Instruments, Ultrasonic Sensing Basics][7]
- [GPS.gov, GPS][8]
- [GPS.gov, GPS Accuracy][9]
- [Analog Devices, Accelerometer and Gyroscopes Sensors: Operation, Sensing, and Applications][10]
- [Bosch Sensortec, BMI260 IMU][11]
- [Tesla, Autopilot and Full Self-Driving Capability][12]
- [Sony Semiconductor Solutions, High Dynamic Range Technology][13]
- [Texas Instruments, Automotive Radar Interference Detection and Mitigation][14]
- [Ouster, What Is Lidar?][15]
- [Analog Devices, The Case of the Misguided Gyro][16]
- [Waymo, Safety Impact dashboard](https://waymo.com/safety/impact/)

[1]: https://www.sony-semicon.com/en/technology/is/index.html "Sony Semiconductor Solutions, Common Technology of Image Sensors"
[2]: https://waymo.com/waymo-driver/ "Waymo, The Waymo Driver"
[3]: https://www.ti.com/en-us/product-category/sensors/mmwave-radar/automotive "Texas Instruments, Automotive mmWave Radar Sensors"
[4]: https://www.bosch-mobility.com/en/mobility-topics/automated-driving-sense-think-act/sense/ "Bosch Mobility, Sense: Reliable Sensor Technology for Automated Driving"
[5]: https://ouster.com/products/hardware/vls-128 "Ouster, VLS-128 Lidar Sensor Specifications"
[6]: https://www.bosch-mobility.com/en/solutions/sensors/ultrasonic-sensor/ "Bosch Mobility, Ultrasonic Sensor"
[7]: https://www.ti.com/lit/an/slaa907d/slaa907d.pdf "Texas Instruments, Ultrasonic Sensing Basics"
[8]: https://www.gps.gov/gps "GPS.gov, GPS"
[9]: https://www.gps.gov/gps-accuracy "GPS.gov, GPS Accuracy"
[10]: https://www.analog.com/en/resources/technical-articles/accelerometer-and-gyroscopes-sensors-operation-sensing-and-applications.html "Analog Devices, Accelerometer and Gyroscopes Sensors: Operation, Sensing, and Applications"
[11]: https://www.bosch-sensortec.com/en/products/motion-sensors/imus/bmi260 "Bosch Sensortec, BMI260 IMU"
[12]: https://www.tesla.com/en_SA/support/autopilot "Tesla, Autopilot and Full Self-Driving Capability"
[13]: https://www.sony-semicon.com/en/technology/mobile/hdr.html "Sony Semiconductor Solutions, High Dynamic Range Technology"
[14]: https://www.ti.com/de-de/video/6266667147001 "Texas Instruments, Automotive Radar Interference Detection and Mitigation"
[15]: https://ouster.com/insights/what-is-lidar "Ouster, What Is Lidar?"
[16]: https://www.analog.com/en/resources/analog-dialogue/raqs/raq-issue-139.html "Analog Devices, The Case of the Misguided Gyro"
