import random
import math
import colorsys
from AnimationBuilder import AnimationBuilder

INTERVAL_MS = 20
builder = AnimationBuilder(INTERVAL_MS)

NUM_LEDS = len(builder.cords)
TOTAL_FRAMES = 800
NUM_BALLS = 4
BALL_RADIUS = 20
GRAVITY = 0.12
TRAIL_DECAY = 0.86   # 0..1, higher = longer trails

MIN_Z = min(c[2] for c in builder.cords)
MAX_Z = max(c[2] for c in builder.cords)
MAX_XY = max(max(abs(c[0]), abs(c[1])) for c in builder.cords) * 0.8


class Ball:
    def __init__(self, hue):
        self.x = random.uniform(-MAX_XY, MAX_XY)
        self.y = random.uniform(-MAX_XY, MAX_XY)
        self.z = random.uniform(MIN_Z + 40, MAX_Z)
        self.vx = random.uniform(-1.2, 1.2)
        self.vy = random.uniform(-1.2, 1.2)
        self.vz = 0.0
        # Bounce speed that roughly returns the ball to the top of the tree
        self.bounce_v = math.sqrt(2 * GRAVITY * (MAX_Z - MIN_Z) * random.uniform(0.6, 0.95))
        r, g, b = colorsys.hsv_to_rgb(hue, 1.0, 1.0)
        self.color = (r * 255, g * 255, b * 255)

    def update(self):
        self.vz -= GRAVITY
        self.x += self.vx
        self.y += self.vy
        self.z += self.vz

        if self.z < MIN_Z:
            self.z = MIN_Z
            self.vz = self.bounce_v  # perfectly elastic floor
        if abs(self.x) > MAX_XY:
            self.vx = -self.vx
            self.x = max(-MAX_XY, min(MAX_XY, self.x))
        if abs(self.y) > MAX_XY:
            self.vy = -self.vy
            self.y = max(-MAX_XY, min(MAX_XY, self.y))


balls = [Ball(i / NUM_BALLS) for i in range(NUM_BALLS)]

# Persistent colour buffer gives the glowing trails
buf = [[0.0, 0.0, 0.0] for _ in range(NUM_LEDS)]

for frame in range(TOTAL_FRAMES):
    for ball in balls:
        ball.update()

    for i in range(NUM_LEDS):
        x, y, z = builder.cords[i]
        px = buf[i]
        px[0] *= TRAIL_DECAY
        px[1] *= TRAIL_DECAY
        px[2] *= TRAIL_DECAY

        for ball in balls:
            dx, dy, dz = x - ball.x, y - ball.y, z - ball.z
            d2 = dx * dx + dy * dy + dz * dz
            if d2 < BALL_RADIUS * BALL_RADIUS:
                k = 1 - math.sqrt(d2) / BALL_RADIUS
                px[0] = max(px[0], ball.color[0] * k)
                px[1] = max(px[1], ball.color[1] * k)
                px[2] = max(px[2], ball.color[2] * k)

        builder.light(i, px[0], px[1], px[2])

    builder.update()

builder.done()
