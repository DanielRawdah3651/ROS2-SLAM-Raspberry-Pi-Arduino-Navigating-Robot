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
This repository contains the architecture, motor control firmware, and launch automation scripts for an autonomous mobile mapping robot built with **ROS 2 Humble**, an **RPLiDAR A1**, a **Raspberry Pi 4 (Master)**, and an **Arduino Uno (Slave)**.

The vehicle autonomously traverses an indoor room while simultaneously generating a metric 2D occupancy grid map in real time using **SLAM Toolbox**. A master–slave architecture separates high-level asynchronous mapping and transform publishing from low-level deterministic motor pulse-width modulation (PWM).

<p align="center">
  <img width="620" alt="Hardware Wiring and Interconnect Schematic" src="ROS2_SLAM_Robot_Photos/fig2_wiring_schematic.png" /><br />
  <sub><b>Fig. 1.</b> System wiring and communication architecture across Raspberry Pi, Arduino, L298N, and RPLiDAR.</sub>
</p>

## Key Capabilities
- **Real-Time 2D SLAM:** Online asynchronous mapping using `slam_toolbox` over live 360° laser scan data.
- **Master–Slave Compute Partitioning:**
  - **Raspberry Pi 4 (Master):** Drives LiDAR acquisition, static transform broadcasting (`tf2_ros`), asynchronous SLAM node lifecycle, and map serialization.
  - **Arduino Uno (Slave):** Controls two high-torque DC geared motors through an L298N H-bridge dual motor driver receiving serial byte packets at 115,200 baud.
- **Multi-Node Automated Launch:** Custom bash pipeline coordinating five concurrent terminal nodes across sensor drivers, transform trees, SLAM mapping, and automated map export via `nav2_map_server`.

## Hardware Specifications

| Component | Function / Interface | Key Parameters |
|---|---|---|
| **Raspberry Pi 4** | Master computer running Ubuntu & ROS 2 Humble | `/dev/ttyUSB0` (LiDAR), `/dev/ttyACM0` (Arduino) |
| **Arduino Uno** | Embedded slave microcontroller | Hardware serial at 115,200 baud, dual-channel PWM |
| **RPLiDAR A1** | 2D 360° laser range finder | 12 m radius, 5.5–10 Hz scan frequency, `/scan` topic |
| **L298N Dual H-Bridge** | Motor driver module | Dual DC motor control with directional GPIO logic |
| **Chassis & Geared Motors** | Two-wheel differential drive + caster | High-traction rubber wheels, geared DC drive |
| **Power Distribution** | Dual battery rails | Isolated logic and high-current motor power rails |

---

## System Architecture and Coordination

The system establishes a distributed processing pipeline between high-level sensor fusion and embedded hardware execution:

```
[ RPLiDAR A1 ] ---> USB Serial (/dev/ttyUSB0) ---> [ sllidar_node ] ---> /scan
                                                                          |
                                                                          v
[ tf2_ros: odom -> base_link -> laser_frame ] --------------------> [ slam_toolbox ]
                                                                          |
                                                                          v
[ Master Node (auto_map_run.py) ] ---> USB Serial (/dev/ttyACM0)         /map
              |                                   |                       |
              v                                   v                       v
      [ nav2_map_server ]                 [ Arduino Uno ]        [ Real-Time Occupancy ]
   (Exports .pgm + .yaml)                [ L298N + Motors ]           [ Grid Map ]
```

### 1. Multi-Terminal Automation Pipeline
Running real-time SLAM requires five separate ROS 2 nodes to operate synchronously. The automated launcher script coordinates the lifecycle across isolated terminal instances with staged delays:

- **Terminal 1 (LiDAR Driver):** Initializes `sllidar_node` on `/dev/ttyUSB0` with `serial_baudrate:=115200`.
- **Terminal 2 (Laser Frame Transform):** Broadcasts static transform from `base_link` to `laser_frame` (`tf2_ros static_transform_publisher 0 0 0 0 0 0 base_link laser_frame`).
- **Terminal 3 (Odometry Frame Transform):** Establishes the spatial frame from `odom` to `base_link`.
- **Terminal 4 (SLAM Toolbox Engine):** Launches `online_async_launch.py` referencing custom filtering and resolution parameters in `slam_params.yaml`.
- **Terminal 5 (Motion Supervisor & Map Saver):** Executes the timed exploratory navigation routine, halts the vehicle, and triggers `nav2_map_server map_saver_cli` to export `room_map.pgm` and `room_map.yaml`.

### 2. Master–Slave Motor Interface
Motor packets are transmitted over serial from Python to the Arduino firmware as ASCII character strings:
- Protocol format: `M <left_pwm> <right_pwm>\n`
- The Arduino microcontroller parses commands, sets directional logic pins, and writes 8-bit analog PWM values (calibrated at `BASE_PWM = 230`, ~90% duty cycle) to ensure balanced wheel velocity across floor surfaces.

---

## Mapping and Verification

<table align="center">
  <tr>
    <td align="center">
      <img width="380" alt="LiDAR Laser Scan in RViz" src="ROS2_SLAM_Robot_Photos/fig3_rviz_laser_scan.jpg" /><br />
      <sub><b>Fig. 2.</b> Raw 360° point-cloud laser scan visualized in RViz.</sub>
    </td>
    <td align="center">
      <img width="380" alt="SLAM Toolbox Mapping Run" src="ROS2_SLAM_Robot_Photos/fig4_slam_toolbox_rviz.png" /><br />
      <sub><b>Fig. 3.</b> Real-time SLAM Toolbox occupancy-grid generation.</sub>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center">
      <img width="480" alt="Generated Occupancy Grid Map" src="ROS2_SLAM_Robot_Photos/fig5_generated_occupancy_map.jpg" /><br />
      <sub><b>Fig. 4.</b> Final serialized occupancy-grid map generated by nav2_map_server.</sub>
    </td>
  </tr>
</table>

### Validation Workflow
1. **Sensor Verification:** Live laser range readings were first isolated and inspected in RViz to ensure reliable point reflection and zero packet drop on the `/scan` topic.
2. **Transform Tree Synchronization:** Frame transformations (`odom -> base_link -> laser_frame`) were verified with `tf2_echo` to prevent frame drift during rotations.
3. **Loop Traversal & Serialization:** The mobile robot completed indoor room sweeps, accurately resolving structural boundaries, doorways, and obstacle corners without map tearing.

---

## Repository Contents
- `Master Code -> Raspberry Pi`: Python motion driver, serial packet supervisor, and map export trigger.
- `Slave Code -> Arduino`: C++ firmware for serial command parsing, directional logic, and PWM motor output.
- `Bash Script`: Production shell script managing ports, transform publishers, sensor nodes, and SLAM launch.
- `ROS2_SLAM_Robot_Photos/`: High-resolution hardware schematics, prototype photographs, RViz point clouds, and output maps.

---

## Acknowledgments
- Slamtec for the [sllidar_ros2](https://github.com/Slamtec/sllidar_ros2) driver interface.
- Steve Macenski and the Nav2 / SLAM Toolbox community for [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox).
