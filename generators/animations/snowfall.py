import random
import math
from AnimationBuilder import AnimationBuilder

INTERVAL_MS = 30
builder = AnimationBuilder(INTERVAL_MS)

NUM_LEDS = len(builder.cords)
TOTAL_FRAMES = 600
NUM_FLAKES = 30
FLAKE_RADIUS = 14

MIN_Z = min(c[2] for c in builder.cords)
MAX_Z = max(c[2] for c in builder.cords)
Z_RANGE = MAX_Z - MIN_Z
MAX_XY = max(max(abs(c[0]), abs(c[1])) for c in builder.cords)

TOP = MAX_Z + 20  # flakes spawn above the tree, vanish below it


class Flake:
    def __init__(self, scatter=False):
        self.respawn(scatter)

    def respawn(self, scatter=False):
        self.x = random.uniform(-MAX_XY, MAX_XY)
        self.y = random.uniform(-MAX_XY, MAX_XY)
        self.z = random.uniform(MIN_Z, TOP) if scatter else TOP
        self.speed = random.uniform(0.6, 1.8)
        self.sway = random.uniform(0.5, 2.0)
        self.phase = random.uniform(0, 2 * math.pi)

    def update(self, frame):
        self.z -= self.speed
        self.x += math.sin(frame * 0.05 + self.phase) * 0.3 * self.sway
        self.y += math.cos(frame * 0.04 + self.phase) * 0.3 * self.sway
        if self.z < MIN_Z - 20:
            self.respawn()


flakes = [Flake(scatter=True) for _ in range(NUM_FLAKES)]

# Each LED gets its own twinkle phase and speed for a starry background
twinkle_phase = [random.uniform(0, 2 * math.pi) for _ in range(NUM_LEDS)]
twinkle_speed = [random.uniform(0.04, 0.12) for _ in range(NUM_LEDS)]

for frame in range(TOTAL_FRAMES):
    for f in flakes:
        f.update(frame)

    for i in range(NUM_LEDS):
        x, y, z = builder.cords[i]

        # Deep-blue twinkling background; only occasionally bright
        tw = math.sin(frame * twinkle_speed[i] + twinkle_phase[i])
        tw = max(0.0, tw) ** 6
        r = 4 + 40 * tw
        g = 10 + 70 * tw
        b = 40 + 120 * tw

        # Snowflakes: white-ish glow, brightest at the flake's centre
        for f in flakes:
            dx = x - f.x
            dy = y - f.y
            dz = z - f.z
            d2 = dx * dx + dy * dy + dz * dz
            if d2 < FLAKE_RADIUS * FLAKE_RADIUS:
                k = 1 - math.sqrt(d2) / FLAKE_RADIUS
                r += 230 * k
                g += 240 * k
                b += 255 * k

        builder.light(i, r, g, b)

    builder.update()

builder.done()
