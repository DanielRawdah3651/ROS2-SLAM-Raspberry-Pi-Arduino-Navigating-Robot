import os
import time
import serial
import subprocess

# Serial setup to Arduino
PORT = "/dev/ttyACM0"
BAUD = 115200

# 90% of 255 is ~230; hardcoded duty cycle limit
BASE_PWM = 230

def send_cmd(ser, left, right):
    """Send motor speed commands (PWM) to the Arduino motor controller."""
    cmd = f"M {left} {right}\n"
    print("Sending:", cmd.strip())
    ser.write(cmd.encode("ascii"))

def main():
    # Connect to Arduino
    ser = serial.Serial(PORT, BAUD, timeout=1)
    time.sleep(2)  # Allow Arduino bootloader to initialize

    try:
        # Predefined exploratory sweep routine for SLAM mapping
        total_time = 12  # Duration in seconds
        start = time.time()

        while time.time() - start < total_time:
            elapsed = time.time() - start

            # Drive forward for majority of interval, rotate periodically
            if elapsed % 15 < 10:
                send_cmd(ser, BASE_PWM, BASE_PWM)
            else:
                send_cmd(ser, -BASE_PWM, BASE_PWM)

            time.sleep(0.2)

        # Stop vehicle motion
        send_cmd(ser, 0, 0)
        time.sleep(1)

        # Serialize and save occupancy grid from slam_toolbox.
        # subprocess does not expand "~" without a shell, so expand it explicitly.
        map_prefix = os.path.expanduser("~/room_map")
        print(f"Saving map to {map_prefix}...")
        result = subprocess.run([
            "ros2", "run", "nav2_map_server", "map_saver_cli",
            "-f", map_prefix
        ], check=False)

        if result.returncode == 0:
            print(f"Map saved to {map_prefix}.pgm and {map_prefix}.yaml")
        else:
            print(f"Map export failed (exit code {result.returncode}).")

    finally:
        # Failsafe: Ensure motors are commanded to stop
        try:
            send_cmd(ser, 0, 0)
        except Exception:
            pass
        ser.close()

if __name__ == "__main__":
    main()
