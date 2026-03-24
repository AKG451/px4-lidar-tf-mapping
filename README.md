# Custom Sensor Integration & Asynchronous Teleop Architecture

## Architecture Overview

Testing obstacle avoidance algorithms and custom payloads requires accurate physical and sensor representation in simulation. Default PX4 drone models often lack the specific payload weights, LiDAR configurations, and TF (Transform) tree setups needed for realistic ROS 2 integration.

Furthermore, standard teleop configurations default to absolute position control, which lacks the fluidity required for precise manual overrides during autonomous testing.

This repository resolves these bottlenecks by introducing a custom sensor-integrated simulation pipeline and an asynchronous velocity-based teleop node.

---

## Demonstration

*(Watch the custom LiDAR integration mapped to RViz2 while navigating via the asynchronous teleop node)*
<video src="https://github.com/user-attachments/assets/2c089edc-1042-4944-bf7d-201042f2dec2" controls="controls" muted="muted" style="max-width: 100%;">
</video>



---

## System Components

### 1. Custom Sensor Integration (`lidar.sdf`)

The default Iris drone model was modified at the SDF level to physically integrate:

- **Custom Payload Box**
  - Added mass, inertia, and collision meshes

- **Top-Mounted LiDAR Ray Sensor**
  - 720 horizontal samples, 10m range
  - Plugin: `libgazebo_ros_ray_sensor.so`
  - ROS 2 topic:
    ```
    /lidar/scan
    ```

---

### 2. Asynchronous MAVLink Teleop (`teleop_pure.py`)

Custom Python node using `pymavlink`:

- Uses body-frame velocity (`LOCAL_POSITION_NED`)
- Controls:
  ```
  vx, vy, vz, yaw
  ```
- Auto-hover when no input is given

---

### 3. Physics Environment (`obstacle.world`)

- Suburban obstacle layout  
- Elevation variation  
- Complex collision meshes  

---

## Core Dependencies

- PX4 Autopilot (SITL)  
- Gazebo Classic (v11)  
- ROS 2 (Humble / Iron)  
- Python 3.x  
  - pymavlink  
  - termios  
  - select  

---

## Execution Pipeline

### 1. Launch Environment & Sensor Suite

```bash
export PX4_SITL_WORLD=/path/to/obstacle.world
make px4_sitl gazebo-classic
```

---

### 2. Visualize LiDAR in RViz2

```bash
rviz2
```

- Add **LaserScan**
- Set topic:

```
/lidar/scan
```

---

### 3. Start Teleop Controller

```bash
python3 teleop_pure.py
```

---

## Expected Behavior

- Teleop initializes MAVLink heartbeat  
- Sends warm-up velocity commands  

- Drone:
  - Arms automatically  
  - Switches to OFFBOARD mode  

- Terminal output:
  ```
  [STATUS] vx vy vz yaw
  ```

- RViz2:
  - Shows real-time LiDAR scan  

- Exit:
  ```
  CTRL + C → MAV_CMD_NAV_LAND
  ```

---

## Next Steps

1. Ensure filenames:
   - `teleop_pure.py`
   - `obstacle.world`
   - `lidar.sdf`

2. Push to GitHub  

3. Add demo video (`rob2.webm`)  

4. Add to LinkedIn  

---

## Highlights

- MAVLink control via pymavlink  
- Custom SDF sensor integration  
- ROS 2 + RViz2 pipeline  
- Async teleoperation  

---

## License

MIT
