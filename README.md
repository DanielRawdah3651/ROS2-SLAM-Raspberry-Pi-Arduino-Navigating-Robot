<h1 align="center">Autonomous SLAM Navigating Robot with ROS 2, LiDAR, Raspberry Pi, and Arduino</h1>

<p align="center">
  <img width="420" alt="ROS 2 SLAM Robot Prototype" src="ROS2_SLAM_Robot_Photos/fig1_robot_prototype.jpg" />
</p>

<p align="center">
  <b>Differential-Drive Autonomous Mapping Mobile Robot</b><br />
  Daniel Rawdah · Manhattan University
</p>

---

## Overview
This repository contains the architecture, motor firmware, and launch automation for an autonomous indoor mapping vehicle powered by **ROS 2**, an **RPLiDAR A1**, a **Raspberry Pi 4**, and an **Arduino Uno**.

The robot autonomously explores unknown indoor spaces while generating a metric 2D occupancy grid map in real time using **SLAM Toolbox**. A **primary–secondary** architecture divides responsibilities cleanly: the Raspberry Pi orchestrates sensor streaming and mapping, while the Arduino manages real-time motor signals.

## Highlights
- **Real-Time 2D SLAM:** Online asynchronous mapping using `slam_toolbox` over live 360° laser scans.
- **Primary–Secondary Control:**
  - **Primary (Raspberry Pi 4):** Handles LiDAR acquisition, transform publishing (`tf2_ros`), asynchronous SLAM, and map serialization.
  - **Secondary (Arduino Uno):** Directs motor pulses via an L298N driver using serial packets received at 115,200 baud.
- **Automated Multi-Node Launch:** Single-command bash script launching five synchronized ROS 2 processes and triggering automated map export with `nav2_map_server`.

## Hardware
- Raspberry Pi 4 (Primary computer, Ubuntu + ROS 2 Humble)
- Arduino Uno (Secondary microcontroller)
- RPLiDAR A1 (360° 2D laser scanner)
- L298N H-Bridge Dual Motor Driver
- 2WD Robot Chassis with Geared DC Motors & Caster
- Dual isolated power rails (logic & motors)

---

## System Architecture

```
                 +-----------------+
                 |   RPLiDAR A1    |
                 +--------+--------+
                          | USB Serial (/dev/ttyUSB0)
                          v
                 +-----------------+
                 |  sllidar_node   | ---> /scan
                 +--------+--------+        |
                                            v
+-----------------------------+    +------------------+
|          tf2_ros            |--->|   slam_toolbox   | ---> /map
| (odom->base_link->laser)    |    +------------------+       |
+-----------------------------+                               v
                                                     [ Live Occupancy Grid ]
+-----------------------------+
|    Primary (Raspberry Pi)   |
|     (auto_map_run.py)       |
+--------------+--------------+
               | USB Serial (/dev/ttyACM0)
               v
+-----------------------------+
|   Secondary (Arduino Uno)   |
|   + L298N & Geared Motors   |
+-----------------------------+
```

### Automation Pipeline
Launching full SLAM manually requires coordinating several active processes. The custom shell script sequences all five stages with timed delays:

1. **LiDAR Driver:** Initializes `sllidar_node` on `/dev/ttyUSB0` at 115,200 baud.
2. **Laser Transform:** Broadcasts static transform from `base_link` to `laser_frame`.
3. **Odometry Frame:** Broadcasts static transform from `odom` to `base_link`.
4. **SLAM Toolbox:** Launches `online_async_launch.py` with tuned parameters.
5. **Motion & Map Saver:** Runs exploratory motion commands, halts, and triggers `nav2_map_server` to export `room_map.pgm` and `.yaml`.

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
- **Sensor Validation:** Verified clean 360° laser reflections in RViz without dropped packets before introducing motion.
- **Coordinate Calibration:** Verified rigid frame alignment (`odom` &rarr; `base_link` &rarr; `laser_frame`) via `tf2_echo` to eliminate rotational map drift.
- **Autonomous Mapping Run:** The vehicle completed room coverage sweeps, clearly mapping wall boundaries, doorways, and obstacle corners into a clean occupancy grid.

---

## Repository Structure
- `Master Code -> Raspberry Pi`: Primary Python navigation driver and map export trigger.
- `Slave Code -> Arduino`: Secondary C++ motor control firmware.
- `Bash Script`: Automated multi-terminal launch script.
- `ROS2_SLAM_Robot_Photos/`: Prototype photos, sensor captures, and output maps.

---

## Acknowledgments
- [sllidar_ros2](https://github.com/Slamtec/sllidar_ros2) driver by Slamtec.
- [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox) by Steve Macenski and the ROS 2 community.
