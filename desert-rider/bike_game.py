
import pygame
import random
import math
import os
import struct
from pathlib import Path

# ============================================================
# DESERT RIDER: EXTREME
# ============================================================

pygame.init()

WIDTH, HEIGHT = 960, 720
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("DESERT RIDER: EXTREME")
clock = pygame.time.Clock()

# Audio is optional
AUDIO = False
try:
    pygame.mixer.init(frequency=22050, size=-16, channels=1)
    AUDIO = True
except pygame.error:
    pass

# Colors
BLACK = (9, 15, 21)
WHITE = (245, 244, 232)
GREY = (100, 110, 115)
DARK = (25, 31, 38)
ROAD = (43, 48, 55)
ROAD_LIGHT = (58, 64, 70)
ROAD_EDGE = (232, 211, 172)
MUTED = (155, 164, 174)
SAND = (194, 145, 91)
SAND_LIGHT = (224, 179, 119)
SAND_DARK = (143, 100, 62)
ORANGE = (255, 145, 55)
CYAN = (73, 220, 230)
RED = (238, 68, 67)
GREEN = (91, 205, 135)
YELLOW = (255, 215, 100)

# Fonts
FONT_SMALL = pygame.font.SysFont("arial", 16, bold=True)
FONT = pygame.font.SysFont("arial", 22, bold=True)
FONT_BIG = pygame.font.SysFont("arial", 42, bold=True)
FONT_TITLE = pygame.font.SysFont("arial", 65, bold=True)

# Road geometry
ROAD_WIDTH = 540
ROAD_LEFT = (WIDTH - ROAD_WIDTH) // 2
ROAD_RIGHT = ROAD_LEFT + ROAD_WIDTH
LANE_WIDTH = ROAD_WIDTH / 3
LANES = [
    int(ROAD_LEFT + LANE_WIDTH * 0.5),
    int(ROAD_LEFT + LANE_WIDTH * 1.5),
    int(ROAD_LEFT + LANE_WIDTH * 2.5)
]

PLAYER_Y = HEIGHT - 145
SAVE_FILE = Path(__file__).with_name("desert_rider_best.txt")

# ============================================================
# HIGH SCORE
# ============================================================

def load_best():
    try:
        value = int(SAVE_FILE.read_text(encoding="utf-8").strip())
        return max(0, value)
    except (OSError, ValueError, UnicodeError):
        return 0


def save_best(score):
    # Replace the score file atomically so an interrupted write is less
    # likely to leave a partially written high-score value.
    try:
        temporary_file = SAVE_FILE.with_suffix(SAVE_FILE.suffix + ".tmp")
        temporary_file.write_text(str(max(0, int(score))), encoding="utf-8")
        temporary_file.replace(SAVE_FILE)
    except (OSError, ValueError):
        pass


best_score = load_best()

# ============================================================
# SOUND
# ============================================================

def make_tone(frequency=440, duration=0.12, volume=0.2):
    if not AUDIO:
        return None

    samples = bytearray()
    sample_rate = 22050

    for i in range(int(sample_rate * duration)):
        fade = min(1, i / 250, (sample_rate * duration - i) / 500)
        value = int(
            32767 * volume * fade *
            math.sin(2 * math.pi * frequency * i / sample_rate)
        )
        samples.extend(struct.pack("<h", value))

    try:
        return pygame.mixer.Sound(buffer=bytes(samples))
    except pygame.error:
        return None


SOUND_CRASH = make_tone(100, 0.35, 0.35)
SOUND_SCORE = make_tone(850, 0.09, 0.18)
SOUND_START = make_tone(600, 0.12, 0.2)

muted = False


def play(sound):
    if AUDIO and not muted and sound:
        sound.play()


# ============================================================
# DRAWING HELPERS
# ============================================================

def draw_text(surface, value, font, color, pos, center=False):
    image = font.render(str(value), True, color)
    rect = image.get_rect()

    if center:
        rect.center = pos
    else:
        rect.topleft = pos

    surface.blit(image, rect)


def panel(surface, rect, color=(17, 29, 39), radius=18):
    pygame.draw.rect(
        surface, color, rect, border_radius=radius
    )
    pygame.draw.rect(
        surface, (75, 96, 104), rect, 2, border_radius=radius
    )


def draw_background(offset):
    screen.fill(SAND)

    # Desert texture
    for i in range(16):
        x = (i * 137 + 35) % WIDTH
        y = (i * 173 + int(offset * 0.25)) % HEIGHT
        pygame.draw.circle(screen, SAND_DARK, (x, y), 2)

    # Distant dunes
    for i in range(3):
        y = 100 + i * 70
        pygame.draw.ellipse(
            screen, SAND_LIGHT,
            (-120 + i * 80, y, 400, 100)
        )
        pygame.draw.ellipse(
            screen, SAND_DARK,
            (WIDTH - 300 - i * 70, y + 25, 400, 100)
        )

    # Road
    pygame.draw.rect(
        screen, ROAD,
        (ROAD_LEFT, 0, ROAD_WIDTH, HEIGHT)
    )

    pygame.draw.rect(
        screen, ROAD_LIGHT,
        (ROAD_LEFT + 9, 0, ROAD_WIDTH - 18, HEIGHT)
    )

    pygame.draw.rect(
        screen, ROAD_EDGE,
        (ROAD_LEFT, 0, 9, HEIGHT)
    )

    pygame.draw.rect(
        screen, ROAD_EDGE,
        (ROAD_RIGHT - 9, 0, 9, HEIGHT)
    )

    # Road borders
    pygame.draw.rect(
        screen, WHITE,
        (ROAD_LEFT + 15, 0, 3, HEIGHT)
    )
    pygame.draw.rect(
        screen, WHITE,
        (ROAD_RIGHT - 18, 0, 3, HEIGHT)
    )

    # Lane markings
    dash_height = 52
    gap = 42
    cycle = dash_height + gap

    for lane in (1, 2):
        x = int(ROAD_LEFT + lane * LANE_WIDTH)

        for y in range(-cycle, HEIGHT + cycle, cycle):
            yy = int((y + offset) % (HEIGHT + cycle) - cycle)

            pygame.draw.rect(
                screen, (190, 190, 175),
                (x - 3, yy, 6, dash_height),
                border_radius=3
            )


def draw_cactus(surface, x, y, scale=1):
    color = (51, 106, 68)

    pygame.draw.rect(
        surface, color,
        (x - 5 * scale, y - 24 * scale,
         10 * scale, 45 * scale),
        border_radius=5
    )

    pygame.draw.rect(
        surface, color,
        (x - 17 * scale, y - 12 * scale,
         10 * scale, 25 * scale),
        border_radius=5
    )

    pygame.draw.rect(
        surface, color,
        (x - 17 * scale, y - 12 * scale,
         17 * scale, 8 * scale),
        border_radius=4
    )

    pygame.draw.rect(
        surface, color,
        (x + 7 * scale, y - 4 * scale,
         10 * scale, 20 * scale),
        border_radius=5
    )

    pygame.draw.rect(
        surface, color,
        (x, y - 4 * scale,
         17 * scale, 8 * scale),
        border_radius=4
    )


# ============================================================
# MOTORCYCLE
# ============================================================

def make_bike():
    surface = pygame.Surface((76, 126), pygame.SRCALPHA)

    # Shadow
    pygame.draw.ellipse(
        surface, (0, 0, 0, 100),
        (7, 12, 62, 108)
    )

    # Tyres
    for y in (10, 83):
        pygame.draw.ellipse(
            surface, (8, 12, 16),
            (25, y, 26, 34)
        )
        pygame.draw.ellipse(
            surface, (130, 145, 150),
            (31, y + 5, 14, 24), 3
        )

    # Frame
    pygame.draw.polygon(
        surface, (20, 28, 36),
        [(38, 25), (18, 55), (24, 94),
         (52, 94), (58, 55)]
    )

    # Fuel tank
    pygame.draw.polygon(
        surface, (20, 147, 195),
        [(38, 28), (23, 48), (28, 76),
         (48, 76), (53, 48)]
    )

    pygame.draw.polygon(
        surface, (12, 87, 125),
        [(38, 35), (29, 52), (34, 70),
         (42, 70), (47, 52)]
    )

    # Seat
    pygame.draw.ellipse(
        surface, (19, 22, 27),
        (27, 56, 22, 27)
    )

    # Handlebar
    pygame.draw.line(
        surface, (210, 215, 215),
        (19, 34), (57, 34), 4
    )

    # Headlight
    pygame.draw.circle(
        surface, YELLOW, (38, 18), 7
    )
    pygame.draw.circle(
        surface, WHITE, (38, 18), 3
    )

    # Tail light
    pygame.draw.rect(
        surface, RED, (32, 104, 12, 5),
        border_radius=2
    )

    return surface


BIKE = make_bike()


def draw_player(x, y, lean):
    rotated = pygame.transform.rotate(BIKE, -lean)
    rect = rotated.get_rect(center=(int(x), int(y)))
    screen.blit(rotated, rect)


# ============================================================
# TRAFFIC AND OBSTACLES
# ============================================================

def draw_car(surface, x, y, color):
    pygame.draw.ellipse(
        surface, (0, 0, 0, 90),
        (x - 27, y - 34, 54, 78)
    )

    pygame.draw.rect(
        surface, (12, 16, 20),
        (x - 25, y - 36, 50, 76),
        border_radius=11
    )

    pygame.draw.rect(
        surface, color,
        (x - 21, y - 38, 42, 74),
        border_radius=10
    )

    pygame.draw.rect(
        surface, (40, 65, 80),
        (x - 15, y - 24, 30, 19),
        border_radius=5
    )

    pygame.draw.rect(
        surface, (30, 45, 55),
        (x - 15, y + 4, 30, 15),
        border_radius=4
    )

    pygame.draw.rect(
        surface, RED,
        (x - 17, y + 29, 10, 5),
        border_radius=2
    )
    pygame.draw.rect(
        surface, RED,
        (x + 7, y + 29, 10, 5),
        border_radius=2
    )

    # Wheels
    for wx in (-24, 24):
        for wy in (-22, 19):
            pygame.draw.rect(
                surface, BLACK,
                (x + wx - 4, y + wy - 8, 8, 16),
                border_radius=3
            )


def draw_rock(surface, x, y):
    points = [
        (x - 17, y + 9),
        (x - 12, y - 11),
        (x + 2, y - 18),
        (x + 17, y - 4),
        (x + 14, y + 12),
        (x - 5, y + 17)
    ]

    pygame.draw.polygon(surface, (83, 78, 68), points)
    pygame.draw.polygon(
        surface, (140, 128, 104),
        points, 3
    )


def draw_barrier(surface, x, y):
    pygame.draw.rect(
        surface, (220, 214, 190),
        (x - 28, y - 12, 56, 24),
        border_radius=4
    )

    for i in range(4):
        pygame.draw.line(
            surface, RED,
            (x - 25 + i * 16, y + 10),
            (x - 10 + i * 16, y - 10), 6
        )


# ============================================================
# PARTICLES
# ============================================================

particles = []


def burst(x, y, color, amount=24):
    for _ in range(amount):
        angle = random.uniform(0, math.tau)
        speed = random.uniform(70, 300)

        particles.append({
            "x": x,
            "y": y,
            "vx": math.cos(angle) * speed,
            "vy": math.sin(angle) * speed,
            "life": random.uniform(0.25, 0.7),
            "max": 0.7,
            "color": color,
            "size": random.randint(2, 5)
        })


def update_particles(dt):
    for p in particles[:]:
        p["x"] += p["vx"] * dt
        p["y"] += p["vy"] * dt
        p["life"] -= dt

        if p["life"] <= 0:
            particles.remove(p)


def draw_particles():
    for p in particles:
        radius = max(
            1, int(p["size"] * p["life"] / p["max"])
        )
        pygame.draw.circle(
            screen, p["color"],
            (int(p["x"]), int(p["y"])), radius
        )


# ============================================================
# GAME STATE
# ============================================================

MENU = "menu"
PLAYING = "playing"
PAUSED = "paused"
GAME_OVER = "game_over"

state = MENU

player_x = WIDTH // 2
player_speed = 420
road_offset = 0

objects = []
spawn_timer = 0
score = 0.0
speed = 330
distance = 0.0
near_misses = 0
shake = 0.0
game_time = 0.0


def reset_game():
    global player_x, objects, spawn_timer
    global score, speed, distance, near_misses
    global road_offset, shake, particles, game_time

    player_x = WIDTH // 2
    objects = []
    spawn_timer = 0.8
    score = 0
    speed = 330
    distance = 0
    near_misses = 0
    road_offset = 0
    shake = 0
    particles = []
    game_time = 0


def spawn_object():
    lane = random.randrange(3)
    kind = random.choices(
        ["car", "rock", "barrier"],
        weights=[60, 25, 15]
    )[0]

    colors = [
        (205, 67, 58),
        (54, 125, 176),
        (221, 170, 63),
        (90, 160, 116),
        (145, 104, 173)
    ]

    objects.append({
        "x": LANES[lane],
        "y": -100,
        "kind": kind,
        "color": random.choice(colors),
        "passed": False
    })


def player_rect():
    return pygame.Rect(
        player_x - 18, PLAYER_Y - 42, 36, 84
    )


def object_rect(obj):
    if obj["kind"] == "car":
        return pygame.Rect(
            obj["x"] - 22, obj["y"] - 34, 44, 68
        )

    if obj["kind"] == "rock":
        return pygame.Rect(
            obj["x"] - 15, obj["y"] - 14, 30, 28
        )

    return pygame.Rect(
        obj["x"] - 26, obj["y"] - 12, 52, 24
    )


def end_game():
    global state, best_score, shake

    state = GAME_OVER
    shake = 15

    play(SOUND_CRASH)
    burst(player_x, PLAYER_Y, ORANGE, 45)
    burst(player_x, PLAYER_Y, RED, 30)

    if int(score) > best_score:
        best_score = int(score)
        save_best(best_score)


# ============================================================
# HUD
# ============================================================

def draw_hud():
    panel(screen, (20, 18, 215, 93))
    draw_text(screen, "SCORE", FONT_SMALL, MUTED, (39, 30))
    draw_text(screen, int(score), FONT_BIG, WHITE, (36, 47))

    panel(screen, (WIDTH - 235, 18, 215, 93))
    draw_text(screen, "BEST", FONT_SMALL, MUTED,
              (WIDTH - 214, 30))
    draw_text(screen, best_score, FONT_BIG, YELLOW,
              (WIDTH - 214, 47))

    panel(screen, (WIDTH // 2 - 85, 18, 170, 55))
    draw_text(
        screen, f"{int(speed)} KM/H",
        FONT, CYAN, (WIDTH // 2, 45), center=True
    )

    draw_text(
        screen, f"NEAR MISSES: {near_misses}",
        FONT_SMALL, WHITE, (25, HEIGHT - 36)
    )

    draw_text(
        screen, "A/D OR ARROWS: STEER   P: PAUSE   M: MUTE",
        FONT_SMALL, WHITE,
        (WIDTH - 25, HEIGHT - 36)
    )


# ============================================================
# MENUS
# ============================================================

def draw_menu():
    draw_background(0)

    # Decorative bike
    draw_player(WIDTH // 2, 390, 0)

    panel(screen, (125, 105, WIDTH - 250, 430))

    draw_text(
        screen, "DESERT RIDER",
        FONT_TITLE, ORANGE,
        (WIDTH // 2, 190), center=True
    )

    draw_text(
        screen, "EXTREME",
        FONT_BIG, WHITE,
        (WIDTH // 2, 250), center=True
    )

    draw_text(
        screen, "DODGE TRAFFIC. SURVIVE THE DESERT.",
        FONT, CYAN,
        (WIDTH // 2, 315), center=True
    )

    draw_text(
        screen, "PRESS ENTER OR SPACE TO START",
        FONT, YELLOW,
        (WIDTH // 2, 475), center=True
    )

    draw_text(
        screen, "A / D OR ARROWS  -  STEER",
        FONT_SMALL, WHITE,
        (WIDTH // 2, 530), center=True
    )

    draw_text(
        screen, "P - PAUSE       M - MUTE",
        FONT_SMALL, MUTED,
        (WIDTH // 2, 560), center=True
    )

    draw_text(
        screen, f"PERSONAL BEST: {best_score}",
        FONT_SMALL, WHITE,
        (WIDTH // 2, 600), center=True
    )


def draw_overlay(title, subtitle):
    shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    shade.fill((3, 8, 14, 185))
    screen.blit(shade, (0, 0))

    panel(screen, (190, 220, WIDTH - 380, 250))

    draw_text(
        screen, title,
        FONT_BIG, ORANGE,
        (WIDTH // 2, 280), center=True
    )

    draw_text(
        screen, subtitle,
        FONT, WHITE,
        (WIDTH // 2, 350), center=True
    )

    draw_text(
        screen, "ENTER / SPACE: CONTINUE",
        FONT_SMALL, YELLOW,
        (WIDTH // 2, 410), center=True
    )

    draw_text(
        screen, "ESC: MAIN MENU",
        FONT_SMALL, MUTED,
        (WIDTH // 2, 440), center=True
    )


# ============================================================
# MAIN LOOP
# ============================================================

running = True

while running:
    dt = min(clock.tick(FPS) / 1000, 0.035)

    # --------------------------------------------------------
    # EVENTS
    # --------------------------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                if state != MENU:
                    state = MENU
                    reset_game()

            if event.key == pygame.K_m:
                muted = not muted

            if event.key in (pygame.K_RETURN, pygame.K_SPACE):

                if state == MENU:
                    reset_game()
                    state = PLAYING
                    play(SOUND_START)

                elif state == PAUSED:
                    state = PLAYING

                elif state == GAME_OVER:
                    reset_game()
                    state = PLAYING
                    play(SOUND_START)

            if event.key == pygame.K_p:

                if state == PLAYING:
                    state = PAUSED

                elif state == PAUSED:
                    state = PLAYING

    # --------------------------------------------------------
    # GAME UPDATE
    # --------------------------------------------------------

    if state == PLAYING:

        game_time += dt

        keys = pygame.key.get_pressed()

        direction = 0

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            direction -= 1

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            direction += 1

        speed = min(330 + game_time * 5, 760)

        player_x += direction * player_speed * dt

        player_x = max(
            ROAD_LEFT + 38,
            min(ROAD_RIGHT - 38, player_x)
        )

        road_offset = (
            road_offset + speed * dt
        ) % 94

        distance += speed * dt
        score += speed * dt / 100

        # Traffic generation
        spawn_timer -= dt

        if spawn_timer <= 0:
            spawn_object()

            spawn_timer = max(
                0.48, 1.15 - game_time * 0.008
            ) * random.uniform(0.85, 1.15)

        # Objects
        p_rect = player_rect()

        for obj in objects[:]:

            obj["y"] += speed * dt

            o_rect = object_rect(obj)

            if p_rect.colliderect(o_rect):
                end_game()
                break

            # Near miss
            if not obj["passed"] and obj["y"] > PLAYER_Y + 35:
                obj["passed"] = True

                if abs(obj["x"] - player_x) < 75:
                    if abs(obj["x"] - player_x) > 29:
                        near_misses += 1
                        score += 30
                        play(SOUND_SCORE)
                        burst(player_x, PLAYER_Y, CYAN, 8)

            if obj["y"] > HEIGHT + 100:
                objects.remove(obj)

        # Particles
        update_particles(dt)

    elif state == GAME_OVER or state == MENU:
        update_particles(dt)

    # --------------------------------------------------------
    # DRAW WORLD
    # --------------------------------------------------------

    draw_background(road_offset)

    # Moving desert scenery
    if state == PLAYING:
        for side in (-1, 1):
            for i in range(4):
                y = int(
                    (i * 220 + road_offset * 1.7) % (HEIGHT + 100)
                    - 60
                )

                x = (
                    ROAD_LEFT - 55
                    if side == -1
                    else ROAD_RIGHT + 55
                )

                draw_cactus(screen, x, y, 1)

    # Traffic
    for obj in objects:

        if obj["kind"] == "car":
            draw_car(
                screen, int(obj["x"]),
                int(obj["y"]), obj["color"]
            )

        elif obj["kind"] == "rock":
            draw_rock(
                screen, int(obj["x"]),
                int(obj["y"])
            )

        else:
            draw_barrier(
                screen, int(obj["x"]),
                int(obj["y"])
            )

    # Player
    if state != GAME_OVER:
        lean = 0

        if state == PLAYING:
            keys = pygame.key.get_pressed()

            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                lean = -12

            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                lean = 12

        draw_player(player_x, PLAYER_Y, lean)

    draw_particles()

    # --------------------------------------------------------
    # UI
    # --------------------------------------------------------

    if state == MENU:
        draw_menu()

    elif state == PLAYING:
        draw_hud()

    elif state == PAUSED:
        draw_hud()
        draw_overlay("PAUSED", "TAKE A BREATHER")

    elif state == GAME_OVER:

        draw_hud()

        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        shade.fill((4, 8, 14, 205))
        screen.blit(shade, (0, 0))

        panel(screen, (185, 165, WIDTH - 370, 390))

        draw_text(
            screen, "CRASHED!",
            FONT_TITLE, RED,
            (WIDTH // 2, 230), center=True
        )

        draw_text(
            screen, f"SCORE: {int(score)}",
            FONT_BIG, WHITE,
            (WIDTH // 2, 330), center=True
        )

        draw_text(
            screen, f"BEST: {best_score}",
            FONT, YELLOW,
            (WIDTH // 2, 390), center=True
        )

        draw_text(
            screen, f"NEAR MISSES: {near_misses}",
            FONT, CYAN,
            (WIDTH // 2, 435), center=True
        )

        draw_text(
            screen, "ENTER / SPACE: PLAY AGAIN",
            FONT, WHITE,
            (WIDTH // 2, 490), center=True
        )

        draw_text(
            screen, "ESC: MAIN MENU",
            FONT_SMALL, MUTED,
            (WIDTH // 2, 530), center=True
        )

    # Mute indicator
    if muted:
        draw_text(
            screen, "MUTED",
            FONT_SMALL, RED, (WIDTH // 2 - 25, 85)
        )

    pygame.display.flip()

pygame.quit()

