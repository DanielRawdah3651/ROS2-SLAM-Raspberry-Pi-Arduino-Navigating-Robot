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

The robot generates a 2D occupancy grid map of an indoor room in real time using **SLAM Toolbox**. A **primary–secondary** setup divides tasks between compute and motor control: the Raspberry Pi collects LiDAR scans and processes SLAM, while the Arduino drives the motors.

> **Design Note on Navigation:** The DC motors on this prototype operate open-loop without wheel encoders. Consequently, the vehicle does not execute autonomous goal navigation or path planning; it performs timed exploratory sweeps while the laser scan streams into SLAM Toolbox to generate and serialize the room map.

## Highlights
- **Real-Time 2D SLAM:** Online asynchronous mapping using `slam_toolbox` over live 360° laser scans.
- **Primary–Secondary Architecture:**
  - **Primary (Raspberry Pi 4):** Reads LiDAR scan data, broadcasts transform frames (`tf2_ros`), runs asynchronous SLAM, and saves the final map.
  - **Secondary (Arduino Uno):** Receives serial motor drive commands at 115,200 baud and generates PWM pulses for the L298N driver.
- **Automated Launch Script:** Single bash script launching five synchronized terminal nodes and triggering map export via `nav2_map_server`.

## Hardware
- Raspberry Pi 4 (Primary computer, Ubuntu + ROS 2 Humble)
- Arduino Uno (Secondary microcontroller)
- RPLiDAR A1 (360° 2D laser scanner)
- L298N H-Bridge Dual Motor Driver
- 2WD Robot Chassis with Geared DC Motors & Caster Wheel
- Dual isolated power rails (logic & motors)

---

## Automation Pipeline
Launching full SLAM manually requires coordinating several active processes. The custom shell script sequences all five stages with timed delays:

1. **LiDAR Driver:** Initializes `sllidar_node` on `/dev/ttyUSB0` at 115,200 baud.
2. **Laser Transform:** Broadcasts static transform from `base_link` to `laser_frame`.
3. **Odometry Frame:** Broadcasts static transform from `odom` to `base_link`.
4. **SLAM Toolbox:** Launches `online_async_launch.py` with custom parameters.
5. **Mapping Routine & Map Saver:** Runs the timed exploratory sweep, halts the robot, and triggers `nav2_map_server` to export `room_map.pgm` and `.yaml`.

---

## Mapping & Verification

<table align="center">
  <tr>
    <td align="center">
      <img width="380" alt="LiDAR Laser Scan in RViz" src="ROS2_SLAM_Robot_Photos/fig3_rviz_laser_scan.jpg" /><br />
      <sub><b>Fig. 1.</b> Raw 360° laser scan points visualized in RViz.</sub>
    </td>
    <td align="center">
      <img width="380" alt="SLAM Toolbox Mapping Run" src="ROS2_SLAM_Robot_Photos/fig4_slam_toolbox_rviz.png" /><br />
      <sub><b>Fig. 2.</b> Real-time SLAM Toolbox occupancy-grid generation.</sub>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center">
      <img width="480" alt="Generated Occupancy Grid Map" src="ROS2_SLAM_Robot_Photos/fig5_generated_occupancy_map.jpg" /><br />
      <sub><b>Fig. 3.</b> Serialized 2D occupancy-grid map exported by nav2_map_server.</sub>
    </td>
  </tr>
</table>

### Workflow
- **Sensor Validation:** Verified clean 360° laser reflections in RViz without dropped packets before introducing movement.
- **Coordinate Frames:** Confirmed rigid frame alignment (`odom` &rarr; `base_link` &rarr; `laser_frame`) via `tf2_echo` to eliminate rotational map distortion.
- **Map Generation:** The vehicle completed room sweeps, accurately resolving structural boundaries, doorways, and obstacle corners into a clean occupancy grid.

---

## Repository Structure
- `Primary Code -> Raspberry Pi`: Primary Python sweep routine and map export trigger.
- `Secondary Code -> Arduino`: Secondary C++ motor control firmware.
- `Bash Script`: Automated multi-terminal launch script.
- `ROS2_SLAM_Robot_Photos/`: Prototype photos, sensor captures, and output maps.

---

## Acknowledgments
- [sllidar_ros2](https://github.com/Slamtec/sllidar_ros2) driver by Slamtec.
- [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox) by Steve Macenski and the ROS 2 community.
