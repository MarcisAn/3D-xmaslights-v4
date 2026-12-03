import random
import math
import colorsys
from AnimationBuilder import AnimationBuilder

INTERVAL_MS = 20
builder = AnimationBuilder(INTERVAL_MS)

NUM_LEDS = len(builder.cords)
TOTAL_FRAMES = 700
DROP_PROB = 0.06
MAX_DROPS = 4
SPEED = 1.8          # ring growth per frame
MAX_RADIUS = 130
RING_WIDTH = 9       # half-thickness of each ring


class Drop:
    def __init__(self, hue):
        self.cx, self.cy, self.cz = random.choice(builder.cords)
        self.age = 0
        self.hue = hue

    @property
    def radius(self):
        return self.age * SPEED

    @property
    def dead(self):
        return self.radius > MAX_RADIUS


drops = []
hue = random.random()

for frame in range(TOTAL_FRAMES):
    if len(drops) < MAX_DROPS and random.random() < DROP_PROB:
        hue = (hue + 0.17) % 1.0
        drops.append(Drop(hue))

    for d in drops:
        d.age += 1
    drops = [d for d in drops if not d.dead]

    for i in range(NUM_LEDS):
        x, y, z = builder.cords[i]
        r = g = b = 0.0

        for d in drops:
            dx, dy, dz = x - d.cx, y - d.cy, z - d.cz
            dist = math.sqrt(dx * dx + dy * dy + dz * dz)

            # Main ring plus a fainter echo ring behind it
            for offset, strength in ((0, 1.0), (22, 0.45)):
                edge = abs(dist - (d.radius - offset))
                if d.radius - offset > 0 and edge < RING_WIDTH:
                    k = (1 - edge / RING_WIDTH) * strength
                    k *= 1 - d.radius / MAX_RADIUS  # fade as it expands
                    cr, cg, cb = colorsys.hsv_to_rgb(d.hue, 0.9, 1.0)
                    r += cr * 255 * k
                    g += cg * 255 * k
                    b += cb * 255 * k

        builder.light(i, r, g, b)

    builder.update()

builder.done()
