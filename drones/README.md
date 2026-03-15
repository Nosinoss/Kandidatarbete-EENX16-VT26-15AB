## Initial Setup

Clone this repo to any places of your choosing:

```
git clone https://git.chalmers.se/ninuss/kandidatarbete-eenx16.git
```

Navigate to the ROS2 workspace source directory:

``` bash
cd ros2_ws/src/
```

Clone the required dependencies:

```
git clone https://github.com/IMRCLab/crazyswarm2.git --recursive --depth 1
git clone https://github.com/IMRCLab/motion_capture_tracking.git --recursive --depth 1
```

Navigate to dir where the Dockerfile is, start and build the docker container (Docker desktop or deamon must be running):

```
docker-compose up -d --build
```

Start a bash termnial inside the container:

```
docker exec -it crazy_search bash
```

Now build the packages and ros dependencies with:

``` bash
. /ws/crazy_search_build.sh
```

# Crazyflie Real Drone Test Setup Guide

### 1. Verify Crazyradio USB Dongle

Insert the USB Crazyradio dongle before starting the Docker container.

Check that it is detected on the Jetson Thor:

```bash
lsusb
```

---

### 2. Build and Start the Docker Container

```bash
docker-compose up -d --build
```

---

### 3. Open a Terminal Inside the Container

```bash
docker exec -it crazy_search bash
```

---

### 4. Rebuild individual packages as needed

To build a single package:

```bash
colcon build --packages-select PACKAGE_NAME --symlink-install
```

---

### 5. Source the Workspace

```bash
source /ws/install/setup.bash
```

---

### 6. Start the Crazyflie Backend

Launch the Crazyflie server (this should list all connected Crazyflies):

```bash
ros2 launch crazyflie launch.py backend:=cflib
```

If everything is working correctly, the terminal should output all detected Crazyflies.

---

### 7. Run a Test Script (New Terminal Required)

Open another terminal and enter the container again:

```bash
docker exec -it crazy_search bash
```

Source the workspace:

```bash
source /ws/install/setup.bash
```

Run the example test script:

```bash
ros2 run crazyflie_example hello_world
```

This script works with one drone by default, but can easily be modified to support multiple drones.

# Crazyflie Simulator Setup Guide

## TEST WITH SIMULATOR CHECKLIST

The simulator setup is mostly the same as the real drone setup. The main difference is that the Crazyflie backend runs in **simulation mode**.

---

### 1. Build and Start the Docker Container

```bash
docker-compose up -d --build
```

---

### 2. Enter the Docker Container

```bash
docker exec -it crazy_search bash
```

---

### 3. Rebuild individual packages as needed

```bash
colcon build --packages-select PACKAGE_NAME --symlink-install
```

---

### 4. Source the Workspace

```bash
source /ws/install/setup.bash
```

---

### 5. Start the Simulator Backend

Instead of running the Crazyflie server with `backend:=cflib`, run it with `backend:=sim`.

```bash
ros2 launch crazyflie launch.py backend:=sim
```

---

### 6. Open the Simulator Visualization

Open a browser and go to:

```
http://127.0.0.1:8080
```

You should see:

- The **visualization tool**
- The **command log**
- All simulated drones

---

### 7. Run Test Scripts (New Terminal Required)

Open another terminal and enter the container again:

```bash
docker exec -it crazy_search bash
```

Source the workspace:

```bash
source /ws/install/setup.bash
```

Run a test script:

```bash
ros2 run crazyflie_examples hello_world
```

This will run the example script using the **simulated drones**.
