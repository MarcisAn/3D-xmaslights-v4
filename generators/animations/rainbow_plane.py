import math
import colorsys
from AnimationBuilder import AnimationBuilder

INTERVAL_MS = 20
builder = AnimationBuilder(INTERVAL_MS)

NUM_LEDS = len(builder.cords)
TOTAL_FRAMES = 480       # one full rotation of the plane, loops seamlessly
TILT_DEG = 40            # how far the plane's normal leans away from vertical
BAND_SIZE = 70.0         # distance between repeats of the rainbow
HUE_CYCLES = 2           # whole rainbow cycles scrolled during the animation
STRIPES = 10             # dark separators per band, for a "barber pole" feel

tilt = math.radians(TILT_DEG)

for frame in range(TOTAL_FRAMES):
    phase = frame / TOTAL_FRAMES
    spin = 2 * math.pi * phase

    # Plane normal: tilted from vertical and rotating around the Z axis
    nx = math.sin(tilt) * math.cos(spin)
    ny = math.sin(tilt) * math.sin(spin)
    nz = math.cos(tilt)

    for i in range(NUM_LEDS):
        x, y, z = builder.cords[i]
        dist = x * nx + y * ny + z * nz  # signed distance to the plane through the origin

        hue = (dist / BAND_SIZE - phase * HUE_CYCLES) % 1.0

        # Soft dark stripes within each colour band
        s = (dist / BAND_SIZE * STRIPES) % 1.0
        val = 0.35 + 0.65 * (0.5 + 0.5 * math.cos(2 * math.pi * s))

        r, g, b = colorsys.hsv_to_rgb(hue, 1.0, val)
        builder.light(i, r * 255, g * 255, b * 255)

    builder.update()

builder.done()
