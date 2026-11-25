### Question 1: SENSE → THINK → ACT

- **SENSE:** Calls `read_sensors()`, where the code for obtaining pixel values is implemented.
- **THINK:** Calls `brain()`, which is currently empty, but where we will implement the autopilot's decision-making logic.
- **ACT:** Calls `move(steer)`, which is responsible for the car's actual movement.


### Question 2: What determines how often the loop runs?

The target frame rate is defined by `FPS = 60`, meaning the simulation aims to execute 60 frames per second. The `clock.tick(FPS)` statement limits the loop to approximately 60 iterations per second. However, the actual frame rate may be lower depending on the computer's computational power. 


### Question 3: What does `on_line()` check?

The `on_line()` function checks whether a given point is located on the dark track line. It first verifies that the coordinates are within the window boundaries, then examines the pixel's RGB values. Darker colors generally have lower RGB values because they contain lower color intensities. The function returns `True` if the sum of the RGB values is less than 300; otherwise, it returns `False`. 


### Question 4: Why does the track use a separate surface from the screen?

The `track` and `screen` are separate surfaces. The `track` contains the actual environment, including the dark line and background, while the `screen` displays the track along with the car and other visual elements. By reading pixel values from the `track` surface, the sensors can detect the underlying line without interference from the car or other objects drawn on the screen.