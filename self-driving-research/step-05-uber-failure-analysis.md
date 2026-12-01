## 1. What Happened? — Incident Timeline

**Date and location:** March 18, 2018, approximately 9:58 p.m.,
Tempe, Arizona.


Uber used a **2017 Volvo XC90** equipped with Uber ATG’s autonomous driving system.  
The vehicle included multiple sensing and computing components, including **LiDAR, cameras, radar, ADS computing/data storage, and GPS/telecommunication hardware**. This is important because it shows that the crash did not happen simply because the vehicle lacked sensors; the failure involved how the overall autonomous-driving system and human supervision worked together.

![Sensor layout of the 2017 Volvo XC90 used by Uber ATG](assets/uber-xc90-sensor-layout.png)

*Figure 1. Sensor-component locations on the 2017 Volvo XC90 equipped with Uber ATG’s ADS. Source: NTSB report HAR-19/03, Figure 5.*


**Operating conditions:** Autonomous mode had been active for
approximately 19 minutes. The roadway was dry.

**Pedestrian:** A woman was crossing outside a marked crosswalk
while pushing a bicycle.

**5.6 seconds before collision:** The automated system first
detected the pedestrian but repeatedly changed its classification
of the object.

**1.2 seconds before collision:** The system determined that
a collision was imminent.

**Final moments:** Uber's braking restrictions prevented an
effective emergency response. The distracted safety driver
attempted to intervene too late.

**Collision:** The vehicle struck the pedestrian at approximately
39 mph. She died from her injuries.

**Primary source:** NTSB, HAR-19/03, Executive Summary and
Section 1.1 — Crash Events.
https://www.ntsb.gov/investigations/AccidentReports/Reports/HAR1903.pdf 


## 2. Which Step of the Self-Driving Loop Failed?

**Sense:** The system detected the pedestrian approximately
5.6 seconds before impact. The primary failure was not the
absence of sensor measurements.

**Perceive:** The system repeatedly classified the pedestrian
as different objects, including a vehicle, an unknown object,
and a bicyclist. Reclassification caused previous tracking
history to be discarded, weakening trajectory prediction.

The NTSB states: “Although the ADS continued to track the pedestrian until the crash, it never accurately classified her as a pedestrian or predicted her path.” (HAR-19/03, Executive Summary, p. v.)

**Plan:** Because the predicted object path was unreliable,
the system did not recognize the collision risk early enough
to generate an effective avoidance response.

**Act:** When the system eventually recognized the imminent
collision, its emergency-handling design delayed the response.
A one-second action-suppression period prevented immediate
intervention, and maximum emergency braking for impact
mitigation was not permitted.

**Main finding:** The failure involved perception and
planning, compounded by restrictions on emergency braking.
Correct sensor detection alone did not ensure safe behavior.

**Primary source:** NTSB HAR-19/03,
Sections 1.5.5.2 (Object Classification and Prediction)
and 1.5.6 (Recorded ADS Parameters), and Section 3
(Conclusions).
https://www.ntsb.gov/investigations/AccidentReports/Reports/HAR1903.pdf  



## 3. Human and Organizational Failures

**Safety operator:**
- The operator was visually distracted by her personal phone instead of continuously monitoring the road and automated system.
- She looked toward the road approximately 1 second before impact and began steering only 0.02 seconds before the collision.

**Uber's system design:**
- Uber disabled Volvo's factory forward-collision warning and automatic emergency braking during autonomous operation.
- Its own emergency-braking design did not provide an adequate independent fallback, leaving the system heavily dependent on operator intervention.

**Organizational failures:**
- Uber inadequately assessed the safety risks of its developmental system.
- Operator supervision was ineffective, and automation complacency was not adequately addressed.
- Removing the second test operator increased workload and reduced safety redundancy.

**Engineering assessment:**
- The operator's distraction was the probable cause identified by the NTSB.
- Uber's inadequate safety culture and organizational safeguards were important contributing factors.
- Additional human operators alone cannot replace effective technical safety measures.

**Primary source:** NTSB HAR-19/03,
Executive Summary (pp. v–vii),
Sections 1.6.3, 1.7.2, 1.8.2–1.8.4,
and 3.2 (Probable Cause).

https://www.ntsb.gov/investigations/AccidentReports/Reports/HAR1903.pdf



## 4. What Changed Afterward?

### Technical Improvements
- Restored Volvo's forward collision warning (FCW) and automatic emergency braking (AEB) during autonomous operation.
- Removed the one-second action-suppression period, allowing emergency braking even when a collision cannot be completely prevented.
- Improved object-path prediction by preserving tracking history after reclassification and considering pedestrians crossing outside marked crosswalks.

### Operational Safety
- Reintroduced two safety operators during public-road testing.
- Implemented real-time driver-attention monitoring using inward-facing cameras, with alerts and supervisor reports.
- Strengthened operator training, fatigue management, and safety procedures.

### Organizational Changes
- Established an independent safety department and separated safety oversight from development and testing.
- Began implementing a formal Safety Management System (SMS).
- Suspended public-road testing after the crash and resumed in December 2018 under stricter operating restrictions.

**Primary source:** NTSB HAR-19/03, Section 1.9,
"Postcrash Changes," pp. 29–32.

https://www.ntsb.gov/investigations/AccidentReports/Reports/HAR1903.pdf



## 5. Engineering Recommendation

**Identified weakness:** Object reclassification caused the system to discard previous tracking information, weakening motion prediction.

**Proposed improvement:** Preserve the tracking history of a consistently identified physical object even when its classification changes.

**Targeted stages:** Perception → Planning.

**Expected benefit:** More consistent trajectory predictions and earlier recognition of possible collisions.

**Validation approach:**
- Compare the original system with a modified tracking-history mechanism.
- Replay identical scenarios involving pedestrians crossing outside marked crosswalks.
- Measure prediction accuracy, time to hazard recognition, and collision or impact outcomes.
- Check that observations from different objects are not incorrectly merged.

**Acceptance criterion (proposed):** Improved hazard-recognition timing without introducing unsafe object associations or worse collision outcomes.

**Source:** NTSB HAR-19/03, Section 1.5.5.2,
"Path Prediction," p. 13.

https://www.ntsb.gov/investigations/AccidentReports/Reports/HAR1903.pdf



## 6. Connection to Our 2D Self-Driving Car

**Similar failure:** Our simulated car may lose the track line, leaving its controller without reliable information about the correct driving path.

**Risk:** If the car continues using its previous steering command indefinitely, it may move farther away from the track instead of recovering.

**Safety response:** After 30 consecutive frames without detecting the line, the vehicle should stop rather than continue driving blindly.

**Validation:**
- Deliberately drive the car off the track.
- Activate autonomous mode and verify that the lost-line condition is detected.
- Check that the vehicle stops after 30 consecutive frames without line detection.
- Verify that the `LINE LOST: STOPPED` warning appears.

**Engineering lesson:** Autonomous systems need reliable fallback behavior when their perception becomes insufficient for safe decision-making.

**Assignment reference:** Step 10, Challenge B — "Fail safely when the line is lost."

## AI Assistance

In the final documentation pass, AI was asked to check the NTSB report against this analysis and locate the assignment-required short quotation. It identified the Executive Summary passage above and verified the cited report sections on tracking, emergency braking, and postcrash changes.

## References

- [National Transportation Safety Board, *Collision Between Vehicle Controlled by Developmental Automated Driving System and Pedestrian*, NTSB/HAR-19/03](https://www.ntsb.gov/investigations/AccidentReports/Reports/HAR1903.pdf)
