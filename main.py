
"""Assignment 1: Make a Car Drive Itself - starter code.

Run it with:  python main.py
Keys: Left/Right arrows = steer   A = autopilot on/off   R = reset   Esc = quit
"""

import math
import pygame
import random


# ---------------- Settings ----------------
WIDTH, HEIGHT = 900, 600
BG_COLOR = (235, 235, 225)       # light floor
LINE_COLOR = (40, 40, 40)        # dark line the car must follow
CAR_COLOR = (220, 60, 50)
SENSOR_COLOR = (0, 120, 255)
FPS = 60                      # loop runs 60 times per second
TURN_RATE = 4.0                  # degrees the car turns per frame at full steer
TRACK_MODE = "custom"  # Change to "oval" for the original track.
TRACK_WIDTH = 30
START = (450, 110, 0) if TRACK_MODE == "custom" else (450, 115, 0)
SENSOR_ANGLES = [-40, -20, 0, 20, 40]
SENSOR_DISTANCE = 25
KP = 0.05                    # pixels ahead of the car
LAP_CHECKPOINT = (555, 480) if TRACK_MODE == "custom" else (450, 485)
CHECKPOINT_RADIUS = 65 if TRACK_MODE == "custom" else 70
START_GATE_TOLERANCE = 35 if TRACK_MODE == "custom" else 40
MIN_SPEED = 2.0
MAX_SPEED = 4.0
MAX_ACCELERATION = 0.05
MAX_DECELERATION = 0.12
NOISE_PROBABILITY = 0.05
OBSTACLE_COLOR = (230, 40, 40)
OBSTACLE_RECT = pygame.Rect(115, 305, 30, 40)
OBSTACLE_SENSOR_DISTANCE = 70
OBSTACLE_SENSOR_START = 14
OBSTACLE_SENSOR_STEP = 2



CUSTOM_WAYPOINTS = [
    (310, 110),  # Upper straight approaches start/finish
    (760, 110),  # Technical corner 1: ~90 degrees
    (760, 385),
    (650, 480),
    (470, 480),
    (385, 370),  # Inner direction-change section
    (275, 370),
    (190, 480),  # Technical corner 2: ~98 degrees
    (130, 420),
    (130, 220),
    (240, 145),
]


class Car:
    def __init__(self, x, y, heading):
        self.x = x
        self.y = y
        self.heading = heading   # degrees: 0 = right, 90 = down (screen y grows downward)
        self.speed = 2.0         # pixels per frame

    def move(self, steer):
        """steer: -1.0 = full left, 0.0 = straight, +1.0 = full right."""
        steer = max(-1.0, min(1.0, steer)) # keep steer between -1 and +1
        self.heading += steer * TURN_RATE # 1. turn
        rad = math.radians(self.heading) # 2. degrees to radians
        self.x += math.cos(rad) * self.speed # 3. move forward in x
        self.y += math.sin(rad) * self.speed # and in y


    def draw(self, screen):
        rad = math.radians(self.heading)
        nose = (self.x + math.cos(rad) * 14, self.y + math.sin(rad) * 14)
        left = (
            self.x + math.cos(rad + 2.5) * 10,
            self.y + math.sin(rad + 2.5) * 10
        )
        right = (
            self.x + math.cos(rad - 2.5) * 10,
            self.y + math.sin(rad - 2.5) * 10
        )
        pygame.draw.polygon(screen, CAR_COLOR, [nose, left, right])


def rounded_closed_path(vertices, radius=45, steps=10):
    """Round polygon corners so the fixed-rate steering model can follow them."""
    points = []
    count = len(vertices)
    for i, corner in enumerate(vertices):
        before = vertices[(i - 1) % count]
        after = vertices[(i + 1) % count]
        dx1, dy1 = corner[0] - before[0], corner[1] - before[1]
        dx2, dy2 = after[0] - corner[0], after[1] - corner[1]
        len1, len2 = math.hypot(dx1, dy1), math.hypot(dx2, dy2)
        ux, uy = dx1 / len1, dy1 / len1
        vx, vy = dx2 / len2, dy2 / len2
        turn = math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
        if abs(turn) < 1e-6:
            points.append(corner)
            continue

        trim = min(radius * math.tan(abs(turn) / 2), 0.42 * len1, 0.42 * len2)
        actual_r = trim / math.tan(abs(turn) / 2)
        start_x, start_y = corner[0] - ux * trim, corner[1] - uy * trim
        side = 1 if turn > 0 else -1
        cx, cy = start_x - uy * side * actual_r, start_y + ux * side * actual_r
        starting_angle = math.atan2(start_y - cy, start_x - cx)

        for j in range(steps + 1):
            angle = starting_angle + turn * j / steps
            points.append((round(cx + actual_r * math.cos(angle)),
                           round(cy + actual_r * math.sin(angle))))
    return points


def make_track():
    """Draw the track once on its own surface, so sensors can read it."""
    track = pygame.Surface((WIDTH, HEIGHT))
    track.fill(BG_COLOR)
    if TRACK_MODE == "oval":
        pygame.draw.ellipse(track, LINE_COLOR, (100, 100, 700, 400), 30)
    else:
        points = rounded_closed_path(CUSTOM_WAYPOINTS)
        pygame.draw.lines(track, LINE_COLOR, True, points, TRACK_WIDTH)
        for x, y in points:
            pygame.draw.circle(track, LINE_COLOR, (x, y), TRACK_WIDTH // 2)
    return track


def make_obstacle_layer():
    """Create an obstacle layer without modifying the line-sensing track."""
    layer = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    pygame.draw.rect(layer, OBSTACLE_COLOR, OBSTACLE_RECT)
    return layer


def draw_track_decorations(screen, font):
    """Draw visual details only on screen, leaving the sensor track untouched."""
    if TRACK_MODE != "custom":
        return
    for x in range(40, WIDTH, 40):
        pygame.draw.line(screen, (229, 230, 221), (x, 0), (x, HEIGHT))
    for y in range(40, HEIGHT, 40):
        pygame.draw.line(screen, (229, 230, 221), (0, y), (WIDTH, y))
    points = rounded_closed_path(CUSTOM_WAYPOINTS)
    pygame.draw.lines(screen, (202, 204, 195), True, points, TRACK_WIDTH + 8)
    for x, y in points:
        pygame.draw.circle(screen, (202, 204, 195), (x, y), (TRACK_WIDTH + 8) // 2)
    pygame.draw.lines(screen, LINE_COLOR, True, points, TRACK_WIDTH)
    for x, y in points:
        pygame.draw.circle(screen, LINE_COLOR, (x, y), TRACK_WIDTH // 2)
    for i in range(6):
        color = (240, 240, 235) if i % 2 == 0 else (110, 110, 110)
        pygame.draw.rect(screen, color, (START[0] - 4, START[1] - 15 + 5*i, 8, 5))
    pygame.draw.circle(screen, (30, 118, 200), LAP_CHECKPOINT, 7, 2)
    screen.blit(font.render("START / FINISH", True, (45, 95, 80)), (465, 64))
    screen.blit(font.render("CHECKPOINT", True, (30, 118, 200)), (530, 515))
    screen.blit(font.render("T1", True, (120, 92, 75)), (789, 85))
    screen.blit(font.render("T2", True, (120, 92, 75)), (175, 515))


# ---------------- SENSE ----------------
def sensor_points(car):
    """Return a list of (x, y) points just ahead of the car."""
    points = []
    for angle in SENSOR_ANGLES:
        angle_rad = math.radians(car.heading + angle)
        sx = car.x + math.cos(angle_rad) * SENSOR_DISTANCE
        sy = car.y + math.sin(angle_rad) * SENSOR_DISTANCE
        points.append((sx, sy))
    return points


def read_sensors(car, track):
    """Return one True/False per sensor point: is it on the dark line?"""
    boolean_readings = []
    for sx, sy in sensor_points(car): 
        if not on_line (track, sx, sy):
            boolean_readings.append(False)
        else:
            boolean_readings.append(True)  

    return boolean_readings


def detect_obstacle(car, obstacle_layer, obstacle_active):
    """Scan straight ahead for red obstacle pixels."""
    if not obstacle_active:
        return False, None

    heading_rad = math.radians(car.heading)

    for distance in range(
        OBSTACLE_SENSOR_START,
        OBSTACLE_SENSOR_DISTANCE + 1,
        OBSTACLE_SENSOR_STEP
    ):
        sx = car.x + math.cos(heading_rad) * distance
        sy = car.y + math.sin(heading_rad) * distance

        if not (0 <= sx < WIDTH and 0 <= sy < HEIGHT):
            continue

        pixel = obstacle_layer.get_at((int(sx), int(sy)))

        if pixel.a > 0 and pixel[:3] == OBSTACLE_COLOR:
            return True, (sx, sy)

    return False, None


def add_sensor_noise(readings):
    """Independently flip each Boolean reading with 5% probability."""
    noisy_readings = []

    for reading in readings:
        if random.random() < NOISE_PROBABILITY:
            noisy_readings.append(not reading)
        else:
            noisy_readings.append(reading)

    return noisy_readings



class SensorFilter:
    """Accept a changed sensor value after three consecutive observations."""

    def __init__(self):
        self.stable = None
        self.candidate = None
        self.counts = None

    def reset(self):
        self.stable = None
        self.candidate = None
        self.counts = None

    def update(self, readings):
        if self.stable is None:
            self.stable = list(readings)
            self.candidate = list(readings)
            self.counts = [0] * len(readings)
            return self.stable.copy()

        for i, reading in enumerate(readings):
            if reading == self.stable[i]:
                self.candidate[i] = reading
                self.counts[i] = 0

            elif reading == self.candidate[i]:
                self.counts[i] += 1

            else:
                self.candidate[i] = reading
                self.counts[i] = 1

            if self.counts[i] >= 3:
                self.stable[i] = self.candidate[i]
                self.counts[i] = 0

        return self.stable.copy()


# ---------------- THINK ----------------
last_steer = 0.0

def brain(readings):
    global last_steer

    active_angles = []

    # Keep the angles of sensors that see the line.
    for angle, detected in zip(SENSOR_ANGLES, readings):
        if detected:
            active_angles.append(angle)

    if active_angles:
        # Aim toward the average detected angle.
        error = sum(active_angles) / len(active_angles)
        steer = KP * error
        # Limit steering to the car's allowed range.
        last_steer = max(-1.0, min(1.0, steer))

    # With no detection, keep the previous steering value.
    return last_steer



def estimate_line_error(readings):
    """Estimate the line direction from active sensor angles."""
    active_angles = [
        angle
        for angle, detected in zip(SENSOR_ANGLES, readings)
        if detected
    ]

    if not active_angles:
        return None

    return sum(active_angles) / len(active_angles)


def adaptive_speed(error):
    """Convert line-direction error into a target speed."""
    if error is None:
        return MIN_SPEED

    normalized_error = min(abs(error) / 40.0, 1.0)

    return MAX_SPEED - (
        MAX_SPEED - MIN_SPEED
    ) * normalized_error


def update_speed(current_speed, target_speed):
    """Approach the target speed with bounded acceleration/deceleration."""
    difference = target_speed - current_speed

    if difference > 0:
        change = min(difference, MAX_ACCELERATION)
    else:
        change = max(difference, -MAX_DECELERATION)

    return current_speed + change

    

# ---------------- Manual driving ----------------
def keyboard_steer():
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
        return -1.0
    if keys[pygame.K_RIGHT]:
        return 1.0
    return 0.0


def on_line(track, x, y):
    """True if the point (x, y) is inside the window and on the dark line."""
    if not (0 <= x < WIDTH and 0 <= y < HEIGHT):
        return False
    r, g, b, _ = track.get_at((int(x), int(y)))
    return r + g + b < 300


def main():
    global last_steer
    wobble = 0.0
    prev_steer = 0.0 
    frames = 0
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Self-driving 2D car")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 26)
    track = make_track()
    obstacle_layer = make_obstacle_layer()
    car = Car(*START)
    autopilot = False
    adaptive_enabled = False
    sensor_mode = "CLEAN"
    sensor_filter = SensorFilter() 
    sensor_filter.reset()
    obstacle_enabled = True
    obstacle_active = False
    obstacle_stop = False
    was_inside_checkpoint = False
    frames_off_line = 0
    steer = 0.0
    last_steer = 0.0
    lost_frames = 0
    line_lost_stop = False
    lap_count = 0
    last_lap_time = None
    lap_start_ms = pygame.time.get_ticks()
    checkpoint_reached = False

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_a:
                    autopilot = not autopilot
                    if not autopilot:
                        lost_frames = 0
                elif event.key == pygame.K_c:
                    adaptive_enabled = not adaptive_enabled
                elif event.key == pygame.K_n:
                    modes = ["CLEAN", "NOISY", "FILTERED"]
                    sensor_mode = modes[
                       (modes.index(sensor_mode) + 1) % len(modes)
                        ]
                    sensor_filter.reset()

                elif event.key == pygame.K_o:
                    obstacle_enabled = not obstacle_enabled
                    if not obstacle_enabled:
                        obstacle_active = False

                elif event.key == pygame.K_r:
                    car = Car(*START)
                    frames_off_line = 0
                    last_steer = 0.0
                    wobble = 0.0
                    prev_steer = 0.0
                    frames = 0
                    lost_frames = 0
                    line_lost_stop = False
                    lap_count = 0
                    last_lap_time = None
                    lap_start_ms = pygame.time.get_ticks()
                    checkpoint_reached = False
                    sensor_filter.reset()
                    obstacle_active = False
                    obstacle_stop = False
                    was_inside_checkpoint = False
                elif (
                    event.key == pygame.K_UP
                    and not line_lost_stop
                    and not obstacle_stop
                    and not (autopilot and adaptive_enabled)
                ):
                    car.speed += 0.5
                elif event.key == pygame.K_DOWN and not (autopilot and adaptive_enabled):
                    car.speed = max(car.speed - 0.5, 0.0)

        clean_readings = read_sensors(car, track)

        if sensor_mode == "CLEAN":
            readings = clean_readings

        elif sensor_mode == "NOISY":
            readings = add_sensor_noise(clean_readings)

        else:  # FILTERED
            noisy_readings = add_sensor_noise(clean_readings)
            readings = sensor_filter.update(noisy_readings)

        if autopilot:
            lost_frames = 0 if any(readings) else lost_frames + 1
            if lost_frames >= 30:
                line_lost_stop = True

        steer = brain(readings) if autopilot else keyboard_steer()  # THINK

        obstacle_detected, obstacle_hit_point = detect_obstacle(
            car,
            obstacle_layer,
            obstacle_active
        )

        if obstacle_detected:
            obstacle_stop = True

        # Adaptive speed control
        if autopilot and adaptive_enabled and not line_lost_stop:
            error = estimate_line_error(readings)
            # Missing perception may slow the car, but must never accelerate it.
            target_speed = min(car.speed, MIN_SPEED) if error is None else adaptive_speed(error)
            # Speeds outside the adaptive range approach it at the normal rate.
            car.speed = update_speed(car.speed, target_speed)

        # Keep the car's 14-pixel extent clear throughout the next move.
        if obstacle_active and car.speed > 0:
            next_heading = math.radians(car.heading + max(-1.0, min(1.0, steer)) * TURN_RATE)
            next_x = car.x + math.cos(next_heading) * car.speed
            next_y = car.y + math.sin(next_heading) * car.speed
            clearance = OBSTACLE_RECT.inflate(28, 28)
            if clearance.clipline(
                (round(car.x), round(car.y)), (round(next_x), round(next_y))
            ):
                obstacle_stop = True

        # Safety always has priority
        if line_lost_stop or obstacle_stop:
            car.speed = 0.0
            steer = 0.0

        previous_x = car.x
        car.move(steer)  # ACT

        # Arm lap detection after visiting the checkpoint
        distance = math.hypot(
        car.x - LAP_CHECKPOINT[0],
        car.y - LAP_CHECKPOINT[1]
        )

        inside_checkpoint = (
            distance <= CHECKPOINT_RADIUS
            and on_line(track, car.x, car.y)
        )

        entered_checkpoint = (
            inside_checkpoint and not was_inside_checkpoint
        )

        if inside_checkpoint:
            checkpoint_reached = True

        if entered_checkpoint and obstacle_enabled:
            obstacle_active = True

        was_inside_checkpoint = inside_checkpoint

        # Detect crossing of the start line from left to right
        crossed_start = (
        previous_x < START[0] <= car.x
        and abs(car.y - START[1]) <= START_GATE_TOLERANCE
        and on_line(track, car.x, car.y)
        )

        if checkpoint_reached and crossed_start:
            lap_count += 1

            now = pygame.time.get_ticks()
            last_lap_time = (now - lap_start_ms) / 1000.0
            lap_start_ms = now

            checkpoint_reached = False


        # Steering-smoothness measurement
        wobble += abs(steer - prev_steer)
        prev_steer = steer
        frames += 1


        if not on_line(track, car.x, car.y):
            frames_off_line += 1
        screen.blit(track, (0, 0))
        draw_track_decorations(screen, font)

        if obstacle_active:
            screen.blit(obstacle_layer, (0, 0))
        car.draw(screen)

        heading_rad = math.radians(car.heading)
        obstacle_sensor_end = (
            car.x + math.cos(heading_rad) * OBSTACLE_SENSOR_DISTANCE,
            car.y + math.sin(heading_rad) * OBSTACLE_SENSOR_DISTANCE,
        )
        pygame.draw.line(screen, (0, 180, 0),
                         (round(car.x), round(car.y)),
                         (round(obstacle_sensor_end[0]), round(obstacle_sensor_end[1])), 2)
        if obstacle_hit_point is not None:
            pygame.draw.circle(screen, (255, 220, 0),
                               (round(obstacle_hit_point[0]), round(obstacle_hit_point[1])), 5)

        for (sx, sy) in sensor_points(car):
            pygame.draw.circle(
                screen, SENSOR_COLOR, (int(sx), int(sy)), 4
            )

        mode = "AUTOPILOT" if autopilot else "MANUAL"

        average_wobble = wobble / frames if frames > 0 else 0.0

        text = (
    f"{mode}   steer {steer:+.2f}   "
    f"frames off line: {frames_off_line}   "
    f"wobble: {average_wobble:.3f}"
)
        
        screen.blit(font.render(text, True, (20, 20, 20)), (12, 12))
        if lost_frames > 0:
            screen.blit(
               font.render(f"lost: {lost_frames}", True, (20, 20, 20)),
                (12, 60)
           )

        if line_lost_stop:
            screen.blit(
               font.render("LINE LOST: STOPPED", True, (220, 40, 40)),
                (12, 84)
                )


        lap_text = (
        f"Laps: {lap_count}   "
        f"Last lap: {last_lap_time:.2f}s"
        if last_lap_time is not None
        else f"Laps: {lap_count}   Last lap: --"
        )

        screen.blit(
        font.render(lap_text, True, (20, 20, 20)),
        (12, 110)
        )

        speed_mode = (
            "ADAPTIVE" if adaptive_enabled and autopilot and not line_lost_stop
            else "ADAPTIVE (inactive)" if adaptive_enabled
            else "FIXED"
        )

        speed_text = (
            f"Speed: {car.speed:.2f} px/frame   "
            f"Speed control: {speed_mode}"
            )

        screen.blit(
        font.render(speed_text, True, (20, 20, 20)),
        (12, 180)
        )


        obstacle_status = (
            "DISABLED" if not obstacle_enabled
            else "ACTIVE" if obstacle_active
            else "WAITING FOR CHECKPOINT"
        )

        screen.blit(
            font.render(f"Obstacle: {obstacle_status}", True, (20, 20, 20)),
            (12, 240)
        )

        if obstacle_stop:
            screen.blit(
                font.render("OBSTACLE DETECTED: STOPPED", True, (220, 40, 40)),
                (12, 270)
            )


        sensor_text = f"Sensors: {sensor_mode}"

        screen.blit(
        font.render(sensor_text, True, (20, 20, 20)),
        (12, 210)
        )
        
        screen.blit(
            font.render(
                "[A] autopilot   [C] speed mode   [R] reset   [Esc] quit",
                True,
                (90, 90, 90)
            ),
            (12, 36)
        )
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()

