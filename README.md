# Kandidatarbete EENX16

Begin by cloning this repo to a place of your choice

# Drones vs Ducks - Setup & Usage Guide

## Initial Setup

Before building or running the project, you must set up the workspace and download all dependencies.

### Linux/macOS

```bash
./setup.sh
```

### Windows

```powershell
.\windows_setup.ps1
```

After setup is complete, all dependency repositories should be downloaded and placed correctly under:

```text
ros2_ws/src
```

---

## Building and Starting the Docker Environment

Build and start the Docker container:

```bash
docker compose up -d --build
```

Once the container has been built, enter it using:

```bash
docker exec -it drones_vs_ducks bash
```

---

## Building the ROS 2 Packages

Inside the Docker container, build the ROS 2 workspace:

```bash
./build.sh
```

---

## Running the Simulation

To launch the project in simulation mode:

```bash
ros2 launch crazyflie launch.py backend:=sim
```

## Running a Control Script

Open another terminal inside the Docker container and run your controller:

```bash
ros2 run <PACKAGE_NAME> <EXECUTABLE_NAME>
```

Example:

```bash
ros2 run search trajectory_flyer
```

This starts the simulator and RViz visualization.

RViz can be viewed in your browser at:

```text
http://localhost:8080
```

---

## Running on Physical Hardware

Before launching on real hardware:

1. Verify that all Motion Capture (MoCap) configuration files are correct.
2. Verify that all Crazyflie YAML files contain the correct IP addresses and settings.

Launch the system using:

```bash
ros2 launch crazyflie launch.py backend:=cflib
```

---

## Running a Control Script

Open another terminal inside the Docker container and run your controller:

```bash
ros2 run <PACKAGE_NAME> <EXECUTABLE_NAME>
```

Example:

```bash
ros2 run search trajectory_flyer
```

---

## Verifying Motion Capture Data

To verify that the motion capture system is communicating correctly with the Crazyswarm2 server:

```bash
ros2 topic echo /poses
```

You should see pose data being published for the tracked drones.

---

## Duck Group Code

For instructions related to the Duck Group's code, refer to:

```text
ros2_ws/src/ducks/README.md
```

---

## Rebuilding Packages

In most cases, you do **not** need to rebuild ROS 2 packages after editing Python source files.

A rebuild is only required when:

- Adding new executables to setup.cfg
- Changing package configuration

Rebuild a specific package with:

```bash
colcon build --packages-select <PACKAGE_NAME> --symlink-install
```

The symlink-install ensures that both environments stay the same if you change the code

---

## Debugging Qualisys

For Qualisys-related troubleshooting and debugging, refer to:

```text
qualisys_debugging.txt
```

---

## Important Notes

- Dependency repositories should be located under `ros2_ws/src`.
- The Docker container must be running before building or launching ROS 2 packages.
- You only need to rebuild packages when adding executables.
- Changes to existing Python files do not require rebuilding when using `--symlink-install`.
- Ensure MoCap and Crazyflie configuration files are correct before running on physical hardware.

---

## Support

If additional questions arise, feel free to contact any member of the project group. Contact information should be available in previous communications from Knut, otherwise mail <ninussbhome@gmail.com>.
