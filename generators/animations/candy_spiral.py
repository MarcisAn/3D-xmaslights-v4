import math
import colorsys
from AnimationBuilder import AnimationBuilder

INTERVAL_MS = 25
builder = AnimationBuilder(INTERVAL_MS)

NUM_LEDS = len(builder.cords)

ARMS = 3          # number of spiral arms
TURNS = 2.0       # how many times each arm winds from bottom to top
ARM_WIDTH = 0.35  # fraction of the cycle that is lit (0..1)
LOOP_FRAMES = 120 # frames for the pattern to shift by one full arm
LOOPS = 4
TOTAL_FRAMES = LOOP_FRAMES * LOOPS

MIN_Z = min(c[2] for c in builder.cords)
MAX_Z = max(c[2] for c in builder.cords)
Z_RANGE = MAX_Z - MIN_Z

geo = []
for x, y, z in builder.cords:
    geo.append((math.atan2(y, x) / (2 * math.pi), (z - MIN_Z) / Z_RANGE))

for frame in range(TOTAL_FRAMES):
    shift = frame / LOOP_FRAMES
    # Slowly drift the base colour: red/white candy cane -> rainbow
    base_hue = (frame / TOTAL_FRAMES) % 1.0

    for i in range(NUM_LEDS):
        a, zn = geo[i]

        phase = (a * ARMS + zn * TURNS * ARMS - shift) % 1.0

        if phase < ARM_WIDTH:
            # Soft edges: sine fade across the width of the arm
            k = math.sin(math.pi * phase / ARM_WIDTH)
            r, g, b = colorsys.hsv_to_rgb(base_hue, 1.0, k)
        else:
            # Dim white background between the stripes
            r, g, b = 0.06, 0.06, 0.08

        builder.light(i, r * 255, g * 255, b * 255)

    builder.update()

builder.done()
