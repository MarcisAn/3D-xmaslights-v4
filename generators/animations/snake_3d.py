import random
import math
import colorsys
from AnimationBuilder import AnimationBuilder

INTERVAL_MS = 25
builder = AnimationBuilder(INTERVAL_MS)

NUM_LEDS = len(builder.cords)
TOTAL_FRAMES = 900
SPEED = 3.0
TURN_RATE = 0.22      # how sharply the snake steers toward the apple (0..1)
SEGMENT_SPACING = 4   # frames of travel between body segments
BODY_RADIUS = 10
HEAD_RADIUS = 16
START_LENGTH = 6
GROWTH = 3


def norm(v):
    m = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2) or 1.0
    return [v[0] / m, v[1] / m, v[2] / m]


def new_apple():
    return list(random.choice(builder.cords))


pos = list(builder.cords[0])
vel = norm([random.uniform(-1, 1) for _ in range(3)])
apple = new_apple()
length = START_LENGTH
history = []

for frame in range(TOTAL_FRAMES):
    # Steer smoothly towards the apple
    want = norm([apple[k] - pos[k] for k in range(3)])
    vel = norm([vel[k] * (1 - TURN_RATE) + want[k] * TURN_RATE for k in range(3)])
    pos = [pos[k] + vel[k] * SPEED for k in range(3)]

    history.insert(0, pos[:])
    del history[length * SEGMENT_SPACING + 1:]

    # Ate the apple?
    if math.dist(pos, apple) < 12:
        length += GROWTH
        apple = new_apple()

    body = history[::SEGMENT_SPACING][:length]
    apple_pulse = 0.6 + 0.4 * math.sin(frame * 0.4)

    for i in range(NUM_LEDS):
        p = builder.cords[i]
        r = g = b = 0.0

        # Apple: pulsing red
        d = math.dist(p, apple)
        if d < 12:
            k = (1 - d / 12) * apple_pulse
            r += 255 * k

        # Snake body: bright head fading into a green->yellow tail
        for idx, seg in enumerate(body):
            radius = HEAD_RADIUS if idx == 0 else BODY_RADIUS
            d = math.dist(p, seg)
            if d < radius:
                k = 1 - d / radius
                if idx == 0:
                    sr, sg, sb = 255, 255, 200
                else:
                    fade = 1 - idx / (len(body) + 1)
                    cr, cg, cb = colorsys.hsv_to_rgb(0.12 + 0.22 * (1 - fade), 1.0, 0.25 + 0.75 * fade)
                    sr, sg, sb = cr * 255, cg * 255, cb * 255
                r = max(r, sr * k * 1.3)
                g = max(g, sg * k * 1.3)
                b = max(b, sb * k * 1.3)

        builder.light(i, r, g, b)

    builder.update()

builder.done()
