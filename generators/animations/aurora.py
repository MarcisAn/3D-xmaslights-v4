import math
import colorsys
from AnimationBuilder import AnimationBuilder

INTERVAL_MS = 30
builder = AnimationBuilder(INTERVAL_MS)

NUM_LEDS = len(builder.cords)
TOTAL_FRAMES = 360  # loops seamlessly (all motion uses whole multiples of 2*pi)

MIN_Z = min(c[2] for c in builder.cords)
MAX_Z = max(c[2] for c in builder.cords)
Z_RANGE = MAX_Z - MIN_Z

# Precompute per-LED geometry once
geo = []
for x, y, z in builder.cords:
    geo.append((math.atan2(y, x), (z - MIN_Z) / Z_RANGE))

for frame in range(TOTAL_FRAMES):
    t = 2 * math.pi * frame / TOTAL_FRAMES

    for i in range(NUM_LEDS):
        angle, zn = geo[i]

        # Overlapping waves: vertical ribbons + swirling around the trunk
        v = (
            math.sin(zn * 6 + t)
            + math.sin(angle * 2 + zn * 3 - t)
            + math.sin(angle * 3 + 2 * t)
        ) / 3.0  # -1..1

        # Aurora palette: green -> teal -> purple
        hue = 0.33 + 0.33 * (v * 0.5 + 0.5)
        # Brighter in "curtain" crests, dark in the troughs
        val = max(0.0, v * 0.5 + 0.55) ** 2

        r, g, b = colorsys.hsv_to_rgb(hue % 1.0, 0.9, val)
        builder.light(i, r * 255, g * 255, b * 255)

    builder.update()

builder.done()
