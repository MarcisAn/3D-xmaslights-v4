import math
import random
from AnimationBuilder import AnimationBuilder

INTERVAL_MS = 25
builder = AnimationBuilder(INTERVAL_MS)

NUM_LEDS = len(builder.cords)
TOTAL_FRAMES = 480
SWEEPS = 3                 # full rotations over the whole animation
TAIL = math.pi * 0.9       # angular length of the fading beam trail
NUM_BLIPS = 8

MIN_Z = min(c[2] for c in builder.cords)
MAX_Z = max(c[2] for c in builder.cords)
Z_RANGE = MAX_Z - MIN_Z

geo = []
for x, y, z in builder.cords:
    geo.append((math.atan2(y, x) % (2 * math.pi), (z - MIN_Z) / Z_RANGE))

# "Contacts": random LEDs that light up (red) when the beam passes over them
blips = random.sample(range(NUM_LEDS), NUM_BLIPS)
blip_glow = {i: 0.0 for i in blips}

for frame in range(TOTAL_FRAMES):
    sweep = (2 * math.pi * SWEEPS * frame / TOTAL_FRAMES) % (2 * math.pi)

    for i in range(NUM_LEDS):
        angle, zn = geo[i]
        behind = (sweep - angle) % (2 * math.pi)  # how far the beam is past this LED

        # Faint range rings (horizontal bands) as a radar grid
        grid = 18 if (zn * 6) % 1.0 < 0.12 else 0
        r, g, b = 0, grid * 0.4, 0

        if behind < TAIL:
            k = (1 - behind / TAIL) ** 2
            r += 40 * k
            g += 255 * k
            b += 60 * k
            if behind < 0.12:  # bright leading edge
                r += 150
                b += 150

        builder.light(i, r, g, b)

    # Blips flare when the beam crosses them, then fade slowly
    for i in blips:
        angle, _ = geo[i]
        behind = (sweep - angle) % (2 * math.pi)
        if behind < 0.15:
            blip_glow[i] = 1.0
        blip_glow[i] *= 0.96
        if blip_glow[i] > 0.02:
            builder.light(i, 255 * blip_glow[i], 40 * blip_glow[i], 0)
            # also light a bit of its neighbours so it's visible
            for j in (i - 1, i + 1):
                if 0 <= j < NUM_LEDS:
                    builder.light(j, 120 * blip_glow[i], 15 * blip_glow[i], 0)

    builder.update()

builder.done()
