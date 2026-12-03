import random
from AnimationBuilder import AnimationBuilder

INTERVAL_MS = 25
builder = AnimationBuilder(INTERVAL_MS)

NUM_LEDS = len(builder.cords)
TOTAL_FRAMES = 600
NUM_COLUMNS = 22
COLUMN_RADIUS = 14

MIN_Z = min(c[2] for c in builder.cords)
MAX_Z = max(c[2] for c in builder.cords)


class Column:
    def __init__(self, scatter=False):
        # Anchor each column to a real LED position so it always hits the tree
        self.x, self.y, _ = random.choice(builder.cords)
        self.tail = random.uniform(40, 90)
        self.speed = random.uniform(1.2, 3.5)
        self.head = random.uniform(MIN_Z, MAX_Z + self.tail) if scatter else MAX_Z + 10

    def update(self):
        self.head -= self.speed
        if self.head + 0 < MIN_Z - self.tail:
            self.__init__()


columns = [Column(scatter=True) for _ in range(NUM_COLUMNS)]

for frame in range(TOTAL_FRAMES):
    for c in columns:
        c.update()

    for i in range(NUM_LEDS):
        x, y, z = builder.cords[i]
        r = g = b = 0.0

        for c in columns:
            if abs(x - c.x) > COLUMN_RADIUS or abs(y - c.y) > COLUMN_RADIUS:
                continue
            d = z - c.head  # negative = behind the head (below it)
            if -c.tail <= d <= 3:
                if d > -6:
                    # Bright white-green head
                    r, g, b = max(r, 180), 255, max(b, 180)
                else:
                    k = 1 + d / c.tail  # 1 near head -> 0 at tail end
                    g = max(g, 255 * k * k)
                    r = max(r, 20 * k)

        builder.light(i, r, g, b)

    builder.update()

builder.done()
