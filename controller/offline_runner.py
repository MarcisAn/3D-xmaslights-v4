import subprocess
import sys
import time

SCRIPTS = ["aurora.py", "bouncing_balls.py", "climbing_axis.py", "comets.py", "expanding_spheres.py", "falling.py", "fire.py", "fireworks.py", "heartbeat.py", "lightning_storm.py", "ripples.py", "snake_3d.py", "snake.py", "showfall.py"]
DELAY = 15  # seconds between scripts

def main():
    cycle = 1
    while True:
        print(f"--- Cycle {cycle} ---")
        for script in SCRIPTS:
            print(f"Running {script}...")
            try:
                subprocess.run([sys.executable, script], check=True, cwd="../generators/animations")
            except FileNotFoundError:
                print(f"Error: {script} not found")
            except subprocess.CalledProcessError as e:
                print(f"{script} exited with code {e.returncode}")
            time.sleep(DELAY)
        cycle += 1

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped.")