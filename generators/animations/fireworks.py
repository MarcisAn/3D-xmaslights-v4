import random
import math
import colorsys
from AnimationBuilder import AnimationBuilder

INTERVAL_MS = 20
builder = AnimationBuilder(INTERVAL_MS)

NUM_LEDS = len(builder.cords)
TOTAL_FRAMES = 700
LAUNCH_PROB = 0.03
MAX_ROCKETS = 2

MIN_Z = min(c[2] for c in builder.cords)
MAX_Z = max(c[2] for c in builder.cords)
Z_RANGE = MAX_Z - MIN_Z

# Horizontal spread of the tree (for choosing launch positions)
MAX_XY = max(max(abs(c[0]), abs(c[1])) for c in builder.cords)


class Rocket:
    """Rises from the bottom, then explodes into an expanding glowing shell."""

    def __init__(self):
        self.x = random.uniform(-MAX_XY * 0.5, MAX_XY * 0.5)
        self.y = random.uniform(-MAX_XY * 0.5, MAX_XY * 0.5)
        self.z = MIN_Z - 10
        self.target_z = MIN_Z + Z_RANGE * random.uniform(0.45, 0.85)
        self.speed = 3.5
        self.exploded = False
        self.age = 0
        self.max_radius = random.uniform(45, 75)
        self.life = 45  # frames the explosion lasts
        r, g, b = colorsys.hsv_to_rgb(random.random(), 0.85, 1.0)
        self.color = (r * 255, g * 255, b * 255)
        self.dead = False

    def update(self):
        if not self.exploded:
            self.z += self.speed
            if self.z >= self.target_z:
                self.exploded = True
        else:
            self.age += 1
            self.z -= 0.3  # drifts down slightly
            if self.age >= self.life:
                self.dead = True

    def intensity_at(self, x, y, z):
        """Return 0..1 brightness this rocket contributes at a point."""
        dx, dy, dz = x - self.x, y - self.y, z - self.z
        dist = math.sqrt(dx * dx + dy * dy + dz * dz)

        if not self.exploded:
            # Rising spark with a short trail beneath it
            if dist < 14 and z <= self.z + 4:
                return max(0.0, 1.0 - dist / 14) * 0.9
            if abs(dx) < 8 and abs(dy) < 8 and self.z - 40 < z < self.z:
                return 0.35 * (1 - (self.z - z) / 40)
            return 0.0

        progress = self.age / self.life
        # Fast ease-out expansion
        radius = self.max_radius * (1 - (1 - progress) ** 3)
        thickness = 10 + 14 * progress
        edge = abs(dist - radius)
        if edge > thickness:
            return 0.0
        fade = (1 - progress) ** 1.5
        return (1 - edge / thickness) * fade


rockets = []

for frame in range(TOTAL_FRAMES):
    if len(rockets) < MAX_ROCKETS and random.random() < LAUNCH_PROB:
        rockets.append(Rocket())

    for r in rockets:
        r.update()
    rockets = [r for r in rockets if not r.dead]

    for i in range(NUM_LEDS):
        x, y, z = builder.cords[i]
        red = green = blue = 0.0
        for r in rockets:
            k = r.intensity_at(x, y, z)
            if k > 0:
                red += r.color[0] * k
                green += r.color[1] * k
                blue += r.color[2] * k
        # Flash towards white at the hot core of a bright explosion
        peak = max(red, green, blue)
        if peak > 200:
            boost = (peak - 200) / 55 * 0.4
            red += (255 - red) * boost
            green += (255 - green) * boost
            blue += (255 - blue) * boost
        builder.light(i, red, green, blue)

    builder.update()

builder.done()
