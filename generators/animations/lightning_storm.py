import random
import math
from AnimationBuilder import AnimationBuilder

INTERVAL_MS = 20
builder = AnimationBuilder(INTERVAL_MS)

NUM_LEDS = len(builder.cords)
TOTAL_FRAMES = 700
STRIKE_MIN_GAP = 45
STRIKE_MAX_GAP = 110

REACH = 32             # max distance between two LEDs in the bolt's path
JAGGEDNESS = 30        # higher = more zig-zag, lower = straighter bolt
GLOW_RADIUS = 14       # LEDs this close to the bolt glow blue-white
LEADER_FRAMES = 4      # the bolt "draws" itself from top to bottom this fast
BOLT_FRAMES = 32       # total life of one strike

cords = builder.cords
MIN_Z = min(c[2] for c in cords)
MAX_Z = max(c[2] for c in cords)
Z_RANGE = MAX_Z - MIN_Z

TOP_LEDS = [i for i, c in enumerate(cords) if (c[2] - MIN_Z) / Z_RANGE > 0.8]


def walk_down(start, max_steps=None):
    """Hop from LED to LED, always heading down, with random sideways wobble."""
    path = [start]
    cur = start
    while max_steps is None or len(path) < max_steps:
        nxt = None
        reach = REACH
        for _ in range(4):  # widen the search if we get stuck
            best, best_score = None, None
            cz = cords[cur][2]
            for j in range(NUM_LEDS):
                if cords[j][2] >= cz - 2:
                    continue
                if math.dist(cords[cur], cords[j]) > reach:
                    continue
                score = cords[j][2] + random.uniform(0, JAGGEDNESS)
                if best is None or score < best_score:
                    best, best_score = j, score
            if best is not None:
                nxt = best
                break
            reach *= 1.5
        if nxt is None:
            break
        path.append(nxt)
        cur = nxt
    return path


def make_bolt():
    """
    Returns {led_index: (intensity, order)} where order (0..1) is how far down
    the bolt that LED is, so the bolt can be revealed top-to-bottom.
    """
    main = walk_down(random.choice(TOP_LEDS))
    nodes = {}  # led -> (strength, order)
    for n, led in enumerate(main):
        nodes[led] = (1.0, n / max(1, len(main) - 1))

    # Side branches forking off the main bolt
    if len(main) >= 6:
        for _ in range(random.randint(1, 2)):
            at = random.randint(2, len(main) - 3)
            branch = walk_down(main[at], max_steps=random.randint(4, 8))
            for n, led in enumerate(branch[1:], 1):
                if led not in nodes:
                    order = min(1.0, (at + n) / max(1, len(main) - 1))
                    nodes[led] = (0.65, order)

    # Every LED near the bolt glows, brightest on the path itself
    lit = {}
    for i in range(NUM_LEDS):
        best = None
        for led, (s, order) in nodes.items():
            d = math.dist(cords[i], cords[led])
            if d < GLOW_RADIUS:
                k = (1 - d / GLOW_RADIUS) * s
                if best is None or k > best[0]:
                    best = (k, order)
        if best:
            lit[i] = best
    return lit


def bolt_brightness(age):
    """Leader stroke, brief dip, big return stroke, then a slow fade."""
    if age < LEADER_FRAMES:
        return 0.8
    if age < LEADER_FRAMES + 2:
        return 0.25
    if age < LEADER_FRAMES + 6:
        return 1.0
    return max(0.0, 0.6 * (1 - (age - LEADER_FRAMES - 6) / (BOLT_FRAMES - LEADER_FRAMES - 6)))


bolt = {}
bolt_age = 999
next_strike = 15

for frame in range(TOTAL_FRAMES):
    if frame >= next_strike:
        bolt = make_bolt()
        bolt_age = 0
        next_strike = frame + random.randint(STRIKE_MIN_GAP, STRIKE_MAX_GAP)

    active = bolt_age < BOLT_FRAMES
    flash = bolt_brightness(bolt_age) if active else 0.0
    reveal = min(1.0, (bolt_age + 1) / LEADER_FRAMES)

    # A brief, subtle flash across the whole tree during the return stroke
    sky = 0.07 * flash if active and LEADER_FRAMES <= bolt_age < LEADER_FRAMES + 8 else 0.0

    for i in range(NUM_LEDS):
        x, y, z = cords[i]
        zn = (z - MIN_Z) / Z_RANGE

        # Dim storm cloud, strongest near the top
        cloud = (0.5 + 0.5 * math.sin(frame * 0.05 + x * 0.05 + y * 0.04)) * zn ** 2
        r = 18 * cloud + 255 * sky * 0.6
        g = 4 * cloud + 255 * sky * 0.6
        b = 45 * cloud + 255 * sky

        if active and i in bolt:
            k, order = bolt[i]
            if order <= reveal:
                bright = min(1.0, k * 1.5) * flash
                # Core is pure white, the surrounding glow is blue-tinted
                r += (110 + 145 * k) * bright
                g += (130 + 125 * k) * bright
                b += 255 * bright

        builder.light(i, r, g, b)

    bolt_age += 1
    builder.update()

builder.done()