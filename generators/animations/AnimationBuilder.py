import time
import sys
import csv
import requests
import gzip

def clamp(x):
    return max(0, min(x, 255))


class AnimationBuilder:
    frames = []
    light_state = []
    cords = []

    def __init__(self, frame_interval_ms) -> None:
        for _ in range(400):
            self.light_state.append((0,0,0))
        with open("../../data/cords.csv", newline="") as csvfile:
            reader = csv.DictReader(csvfile)
            cords = []
            for row in reader:
                cords.append((float(row["x"]), float(row["y"]), float(row["z"])))
            self.cords = cords
        self.interval = frame_interval_ms

    def light(self, index, red, green, blue):
        self.light_state[index] = (clamp(int(red)), clamp(int(green)), clamp(int(blue)))

    def update(self):
        self.frames.append(self.light_state.copy())

    def wait(self, number_of_frames):
        for _ in range(number_of_frames):
            self.frames.append(self.light_state.copy())

    def done(self):
        color_bytes = []
        for frame in self.frames:
            for led in frame:
                for v in led:
                    color_bytes.append(clamp(v))

        print("Animācijas garums kadros:", int(len(color_bytes)/3/400))
        print("Animācijas lielums baitos (pirms saspiešanas):", len(color_bytes))
        color_bytes = gzip.compress(bytearray(color_bytes))

        print("Animācijas lielums baitos:", len(color_bytes))
        req = requests.post(
            "https://ledserver.marcisandersons.lv/animationIsGenerated",
            # "http://localhost:3000/animationIsGenerated",
            data=color_bytes,
        )
        requests.post(
            "https://ledserver.marcisandersons.lv/setAnimationSpeed",
            # "http://localhost:3000/setAnimationSpeed",
            json={"interval": self.interval},
        )
        print("HTTP Status code:", req.status_code)
