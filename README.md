<h1 align="center">LiDAR SLAM Mapping Robot with ROS 2, Raspberry Pi, and Arduino</h1>

<p align="center">
  <img width="420" alt="ROS 2 SLAM Robot Prototype" src="ROS2_SLAM_Robot_Photos/fig1_robot_prototype.jpg" />
</p>

<p align="center">
  <b>Differential-Drive Indoor Mapping Robot</b><br />
  Daniel Rawdah · Manhattan University
</p>

---

## Overview
This repository contains the software and motor control firmware for a mobile indoor mapping robot built with **ROS 2**, an **RPLiDAR A1**, a **Raspberry Pi 4**, and an **Arduino Uno**.

The robot generates a 2D occupancy grid map of an indoor room using **SLAM Toolbox**. A **primary–secondary** setup divides tasks between compute and motor control: the Raspberry Pi collects LiDAR scans and runs SLAM, while the Arduino drives the motors.

> **Scope:** This project generates maps only. It does not perform autonomous goal navigation or path planning. The DC motors run open-loop without wheel encoders, so the robot has no wheel odometry; it executes a timed exploratory sweep while SLAM Toolbox builds the map from the laser scans.

## Highlights
- **2D SLAM:** Online asynchronous mapping using `slam_toolbox` over live 360° laser scans.
- **Primary (Raspberry Pi 4):** Reads LiDAR scan data, publishes static transform frames (`tf2_ros`), runs SLAM, and saves the final map.
- **Secondary (Arduino Uno):** Receives serial motor commands at 115,200 baud and generates PWM signals for the L298N driver.
- **Launch Script:** One bash script starts the five processes and triggers map export via `nav2_map_server`.

## Hardware
- Raspberry Pi 4 (primary computer, Ubuntu + ROS 2 Humble)
- Arduino Uno (secondary microcontroller)
- RPLiDAR A1 (360° 2D laser scanner)
- L298N H-Bridge Dual Motor Driver
- 2WD Robot Chassis with Geared DC Motors & Caster Wheel
- Dual isolated power rails (logic & motors)

---

## Launch Sequence
The shell script starts five stages with timed delays:

1. **LiDAR Driver:** Starts `sllidar_node` on `/dev/ttyUSB0` at 115,200 baud.
2. **Laser Transform:** Publishes a static transform from `base_link` to `laser_frame`.
3. **Odom Frame:** Publishes a static identity transform from `odom` to `base_link` (see note below).
4. **SLAM Toolbox:** Launches `online_async_launch.py`.
5. **Mapping Sweep:** Runs the timed exploratory sweep, stops the robot, and calls `nav2_map_server` to export `~/room_map.pgm` and `~/room_map.yaml`.

### Odometry and TF Note
Because the platform has no wheel encoders, there is no wheel odometry. The `odom` → `base_link` transform is a static identity transform supplied only so the TF tree is complete. It does not represent the robot's motion. Pose estimation relies on SLAM Toolbox scan matching, and map quality was not quantitatively evaluated.

---

## Mapping Results

<table align="center">
  <tr>
    <td align="center">
      <img width="380" alt="LiDAR Laser Scan in RViz" src="ROS2_SLAM_Robot_Photos/fig3_rviz_laser_scan.jpg" /><br />
      <sub><b>Fig. 1.</b> Raw 360° laser scan points visualized in RViz.</sub>
    </td>
    <td align="center">
      <img width="380" alt="SLAM Toolbox Mapping Run" src="ROS2_SLAM_Robot_Photos/fig4_slam_toolbox_rviz.png" /><br />
      <sub><b>Fig. 2.</b> SLAM Toolbox occupancy-grid generation in RViz.</sub>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center">
      <img width="480" alt="Generated Occupancy Grid Map" src="ROS2_SLAM_Robot_Photos/fig5_generated_occupancy_map.jpg" /><br />
      <sub><b>Fig. 3.</b> 2D occupancy-grid map exported by nav2_map_server.</sub>
    </td>
  </tr>
</table>

### Workflow
- **Sensor validation:** Checked the laser scan in RViz before introducing movement.
- **Coordinate frames:** Inspected the TF frames (`odom`, `base_link`, `laser_frame`) with `tf2_echo`.
- **Map generation:** During mapping trials, the robot generated 2D occupancy-grid representations of the indoor environment, capturing major structural boundaries and visible obstacles.

---

## Setup
**Dependencies:** Ubuntu with ROS 2 Humble, `slam_toolbox`, `nav2_map_server`, [`sllidar_ros2`](https://github.com/Slamtec/sllidar_ros2), Python 3 with `pyserial`, and the Arduino IDE.

1. Upload `Secondary Code -> Arduino.ino` to the Arduino Uno.
2. Connect the RPLiDAR (`/dev/ttyUSB0`) and Arduino (`/dev/ttyACM0`) to the Raspberry Pi.
3. Run `bash "Bash Script"` from the repository folder.

The maps are saved to the home directory as `room_map.pgm` and `room_map.yaml`.

---

## Repository Structure
- `Primary Code -> Raspberry Pi.py`: Python sweep routine and map export trigger.
- `Secondary Code -> Arduino.ino`: Arduino motor control firmware.
- `Bash Script`: Multi-terminal launch script.
- `ROS2_SLAM_Robot_Photos/`: Prototype photo, RViz captures, and output map.
- `LICENSE`: MIT license.

---

## Acknowledgments
- [sllidar_ros2](https://github.com/Slamtec/sllidar_ros2) driver by Slamtec.
- [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox) by Steve Macenski and the ROS 2 community.
