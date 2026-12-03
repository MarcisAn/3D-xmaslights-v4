import random
import math
from AnimationBuilder import AnimationBuilder

INTERVAL_MS = 20
builder = AnimationBuilder(INTERVAL_MS)

NUM_LEDS = len(builder.cords)
TOTAL_FRAMES = 700
BOLT_RADIUS = 13
STRIKE_MIN_GAP = 40
STRIKE_MAX_GAP = 110

MIN_Z = min(c[2] for c in builder.cords)
MAX_Z = max(c[2] for c in builder.cords)
Z_RANGE = MAX_Z - MIN_Z
MAX_XY = max(max(abs(c[0]), abs(c[1])) for c in builder.cords)


def make_bolt():
    """Jagged path from above the tree to the ground, with an optional branch."""
    def path(x, y, z_start, z_end, jitter):
        pts = []
        z = z_start
        while z > z_end:
            pts.append((x, y, z))
            x += random.uniform(-jitter, jitter)
            y += random.uniform(-jitter, jitter)
            z -= random.uniform(6, 12)
        return pts

    x = random.uniform(-MAX_XY * 0.5, MAX_XY * 0.5)
    y = random.uniform(-MAX_XY * 0.5, MAX_XY * 0.5)
    main = path(x, y, MAX_Z + 10, MIN_Z - 5, 12)
    pts = list(main)

    # Fork off the main bolt partway down
    bx, by, bz = random.choice(main[len(main) // 4: 3 * len(main) // 4])
    pts += path(bx, by, bz, bz - random.uniform(40, 80), 16)

    # Which LEDs are touched by the bolt, and how strongly
    lit = {}
    for i in range(NUM_LEDS):
        x, y, z = builder.cords[i]
        best = 0.0
        for px, py, pz in pts:
            d2 = (x - px) ** 2 + (y - py) ** 2 + (z - pz) ** 2
            if d2 < BOLT_RADIUS ** 2:
                best = max(best, 1 - math.sqrt(d2) / BOLT_RADIUS)
        if best > 0:
            lit[i] = best
    return lit


def bolt_brightness(age):
    """Flicker: strong flash, brief dip, second flash, then slow decay."""
    if age < 3:
        return 1.0
    if age < 5:
        return 0.15
    if age < 8:
        return 0.9
    return max(0.0, 0.5 * (1 - (age - 8) / 18))


bolt = {}
bolt_age = 999
next_strike = 20

for frame in range(TOTAL_FRAMES):
    if frame >= next_strike:
        bolt = make_bolt()
        bolt_age = 0
        next_strike = frame + random.randint(STRIKE_MIN_GAP, STRIKE_MAX_GAP)

    flash = bolt_brightness(bolt_age) if bolt_age < 26 else 0.0
    sky_flash = flash * 0.18  # whole tree briefly brightens with the strike

    for i in range(NUM_LEDS):
        x, y, z = builder.cords[i]
        zn = (z - MIN_Z) / Z_RANGE

        # Roiling storm cloud: deep purple, strongest near the top
        cloud = 0.5 + 0.5 * math.sin(frame * 0.05 + x * 0.05 + y * 0.04)
        cloud *= zn ** 2
        r = 25 * cloud + 255 * sky_flash * 0.7
        g = 5 * cloud + 255 * sky_flash * 0.7
        b = 60 * cloud + 255 * sky_flash

        # The bolt itself: white core tinted blue
        k = bolt.get(i, 0.0) * flash
        if k > 0:
            r += 255 * k
            g += 255 * k
            b += 255 * k

        builder.light(i, r, g, b)

    bolt_age += 1
    builder.update()

builder.done()
