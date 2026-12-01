# Step 3 — Levels of Driving Automation

## SAE Levels of Driving Automation

The level definitions below follow SAE J3016's division of driving, supervision, and fallback responsibilities. [1]

| Level | Name | Who steers and brakes? | Who must watch the road? | Who handles an emergency? | One real example |
|---|---|---|---|---|---|
| 0 | No Driving Automation | Human driver | Human driver | Human driver | Conventional manually driven car |
| 1 | Driver Assistance | System assists with steering OR speed; driver handles the rest. | Human driver | Human driver | Adaptive cruise control (ACC) |
| 2 | Partial Driving Automation | System controls steering AND speed; driver supervises. | Human driver | Human driver | Adaptive cruise control + lane centering |
| 3 | Conditional Driving Automation | Automated system | Automated system while engaged | System handles driving; human takes over when requested. | Mercedes-Benz DRIVE PILOT |
| 4 | High Driving Automation | Automated system | Automated system | Automated system, including fallback | Waymo driverless robotaxi |
| 5 | Full Driving Automation | Automated system | Automated system | Automated system | No real-world example currently available | 



## Real-World Driving Automation Systems

| Product | SAE Level | Evidence |
|---|---|---|
| Ordinary Adaptive Cruise Control (ACC) | 1 | Controls vehicle speed and following distance, while the driver remains responsible for steering and monitoring the road. [1] |
| Tesla Full Self-Driving (Supervised) | 2 | Controls steering, acceleration, and braking, but requires continuous driver supervision. [2] |
| comma.ai openpilot | 2 | Assists with steering and speed control, while the driver must continuously supervise and remain ready to intervene. [3] |
| Mercedes-Benz DRIVE PILOT | 3 | Performs the driving task under approved conditions, but the driver must remain available to take over when requested. [4] |
| Waymo Robotaxis | 4 | Operate without human supervision and handle driving and fallback within defined operating conditions. [5] |


## Why Is Level 3 the Trickiest Level for Humans?

Level 3 is considered the trickiest level because the car performs the driving automatically but may suddenly require the human driver to take over. During automated driving, the driver might be reading a book or doing another activity, meaning their attention is not focused on the road. When the system requests takeover, the driver must quickly understand the current situation and regain control. This transition can be dangerous because humans need time to understand an unexpected situation and react correctly. [1] [4]

## AI Assistance

In the final documentation pass, AI was asked to verify the SAE definitions and the five product classifications. It identified SAE's responsibility table and manufacturer/operator descriptions of supervision and fallback for the named systems.

## References

- [SAE International, Automated Driving: Levels of Driving Automation][1]
- [Tesla, Full Self-Driving (Supervised) Dashboard][2]
- [comma.ai, openpilot Safety][3]
- [Mercedes-Benz, Introducing DRIVE PILOT][4]
- [Waymo, Safety Methodologies and Safety Readiness Determinations][5]

[1]: https://www.sae.org/binaries/content/assets/cm/content/news/press-releases/pathway-to-autonomy/automated_driving.pdf "SAE International, Automated Driving: Levels of Driving Automation"
[2]: https://www.tesla.com/fsd-evidence-dashboard "Tesla, Full Self-Driving (Supervised) Dashboard"
[3]: https://docs.comma.ai/SAFETY/ "comma.ai, openpilot Safety"
[4]: https://group.mercedes-benz.com/dokumente/innovation/sonstiges/2023-03-06-vssa-mercedes-benz-drive-pilot.pdf "Mercedes-Benz, Introducing DRIVE PILOT"
[5]: https://waymo.com/research/waymos-safety-methodologies-and-safety-readiness/ "Waymo, Safety Methodologies and Safety Readiness Determinations"
