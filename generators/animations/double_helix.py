import math
from AnimationBuilder import AnimationBuilder

INTERVAL_MS = 25
builder = AnimationBuilder(INTERVAL_MS)

NUM_LEDS = len(builder.cords)
TURNS = 3.0               # turns of each strand from bottom to top
STRAND_WIDTH = 0.30       # half-width of a strand in radians around the trunk
TOTAL_FRAMES = 360        # one full rotation, loops seamlessly
PULSES = 3                # bright pulses travelling up each strand

MIN_Z = min(c[2] for c in builder.cords)
MAX_Z = max(c[2] for c in builder.cords)
Z_RANGE = MAX_Z - MIN_Z

TWO_PI = 2 * math.pi

# Work in (angle, height) space so it fits any tree shape
geo = [(math.atan2(y, x), (z - MIN_Z) / Z_RANGE) for x, y, z in builder.cords]

STRANDS = [
    (0.0, (0, 200, 255)),        # cyan
    (math.pi, (255, 40, 200)),   # magenta
]


def angle_diff(a, b):
    d = (a - b + math.pi) % TWO_PI - math.pi
    return abs(d)


for frame in range(TOTAL_FRAMES):
    rotation = TWO_PI * frame / TOTAL_FRAMES

    for i in range(NUM_LEDS):
        angle, zn = geo[i]
        r = g = b = 4.0  # faint ambient glow so the tree never goes fully dark

        for phase, (cr, cg, cb) in STRANDS:
            strand_angle = zn * TURNS * TWO_PI + rotation + phase
            d = angle_diff(angle, strand_angle)
            if d < STRAND_WIDTH:
                k = 1 - d / STRAND_WIDTH

                # Pulses riding up the strand
                wave = 0.5 + 0.5 * math.cos(TWO_PI * (zn * PULSES - frame / TOTAL_FRAMES * PULSES))
                bright = 0.35 + 0.65 * wave ** 3

                r += cr * k * bright
                g += cg * k * bright
                b += cb * k * bright

                # Whiten the crest of a pulse
                if wave > 0.9:
                    w = (wave - 0.9) * 10 * k * 120
                    r += w
                    g += w
                    b += w

        builder.light(i, r, g, b)

    builder.update()

builder.done()
