import random
import math
import colorsys
from AnimationBuilder import AnimationBuilder

INTERVAL_MS = 20
builder = AnimationBuilder(INTERVAL_MS)

NUM_LEDS = len(builder.cords)
TOTAL_FRAMES = 700
NUM_COMETS = 5
TAIL_FRAMES = 40       # how long the tail is (in frames of history)
HEAD_RADIUS = 14

MIN_Z = min(c[2] for c in builder.cords)
MAX_Z = max(c[2] for c in builder.cords)
TWO_PI = 2 * math.pi

# Per-LED polar info: (angle, height, distance from trunk axis)
geo = [(math.atan2(y, x), z, math.hypot(x, y)) for x, y, z in builder.cords]
RADIUS_REF = max(g[2] for g in geo) * 0.6  # used to convert angle -> arc length


class Comet:
    def __init__(self, scatter=False):
        self.angle = random.uniform(0, TWO_PI)
        self.z = random.uniform(MIN_Z, MAX_Z) if scatter else MIN_Z - 10
        self.climb = random.uniform(1.2, 2.6)          # height units per frame
        self.spin = random.choice((-1, 1)) * random.uniform(0.05, 0.11)
        self.hue = random.random()
        self.trail = []  # list of (angle, z), newest first

    def update(self):
        self.angle += self.spin
        self.z += self.climb
        self.hue = (self.hue + 0.004) % 1.0
        self.trail.insert(0, (self.angle, self.z))
        del self.trail[TAIL_FRAMES:]
        if self.z > MAX_Z + 30:
            self.__init__()


comets = [Comet(scatter=True) for _ in range(NUM_COMETS)]

for frame in range(TOTAL_FRAMES):
    for c in comets:
        c.update()

    for i in range(NUM_LEDS):
        angle, z, rad = geo[i]
        # Use the LED's own radius when it has one, otherwise the reference
        arm = max(rad, RADIUS_REF * 0.3)
        r = g = b = 0.0

        for c in comets:
            cr, cg, cb = colorsys.hsv_to_rgb(c.hue, 0.85, 1.0)
            for age, (ca, cz) in enumerate(c.trail):
                dz = z - cz
                if abs(dz) > HEAD_RADIUS:
                    continue
                da = (angle - ca + math.pi) % TWO_PI - math.pi
                arc = da * arm
                if abs(arc) > HEAD_RADIUS:
                    continue
                d = math.sqrt(dz * dz + arc * arc)
                if d < HEAD_RADIUS:
                    fade = (1 - age / TAIL_FRAMES) ** 2
                    k = (1 - d / HEAD_RADIUS) * fade
                    r += 255 * (cr * 0.8 + 0.2) * k if age == 0 else 255 * cr * k
                    g += 255 * (cg * 0.8 + 0.2) * k if age == 0 else 255 * cg * k
                    b += 255 * (cb * 0.8 + 0.2) * k if age == 0 else 255 * cb * k

        builder.light(i, r, g, b)

    builder.update()

builder.done()
