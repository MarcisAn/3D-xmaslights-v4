import math
from AnimationBuilder import AnimationBuilder

INTERVAL_MS = 20
builder = AnimationBuilder(INTERVAL_MS)

NUM_LEDS = len(builder.cords)
BEAT_FRAMES = 75       # frames per heartbeat
BEATS = 8
TOTAL_FRAMES = BEAT_FRAMES * BEATS

MIN_Z = min(c[2] for c in builder.cords)
MAX_Z = max(c[2] for c in builder.cords)
CENTER = (0.0, 0.0, (MIN_Z + MAX_Z) / 2)
MAX_DIST = max(math.dist(c, CENTER) for c in builder.cords)


def bump(t, centre, width):
    return math.exp(-((t - centre) / width) ** 2)


def pulse(t):
    """'lub-dub': a big beat followed by a smaller one. t in 0..1."""
    return bump(t, 0.08, 0.05) + 0.65 * bump(t, 0.28, 0.05)


for frame in range(TOTAL_FRAMES):
    t = (frame % BEAT_FRAMES) / BEAT_FRAMES
    p = pulse(t)

    # Shockwave rings that leave the heart on each beat
    ring1 = max(0.0, (t - 0.05)) * 2.2 * MAX_DIST
    ring2 = max(0.0, (t - 0.25)) * 2.2 * MAX_DIST

    # Slow breathing glow between beats
    rest = 0.12 + 0.05 * math.sin(2 * math.pi * frame / BEAT_FRAMES)

    for i in range(NUM_LEDS):
        d = math.dist(builder.cords[i], CENTER)
        dn = d / MAX_DIST

        # Heart glow: radius swells with each beat
        core_radius = 0.35 + 0.45 * p
        core = max(0.0, 1 - dn / core_radius) ** 1.5

        # Shock rings
        ring = 0.0
        for rr, strength in ((ring1, 1.0), (ring2, 0.6)):
            if rr > 0:
                edge = abs(d - rr)
                if edge < 12:
                    ring += (1 - edge / 12) * strength * max(0.0, 1 - rr / MAX_DIST)

        k = min(1.0, rest * (1 - dn * 0.5) + core * (0.4 + 0.6 * p) + ring * 0.8)
        # Deep red -> hot pink/white at the brightest
        r = 255 * k
        g = 255 * max(0.0, k - 0.6) * 1.2 + 15 * k
        b = 255 * max(0.0, k - 0.5) * 0.9 + 25 * k
        builder.light(i, r, g, b)

    builder.update()

builder.done()
