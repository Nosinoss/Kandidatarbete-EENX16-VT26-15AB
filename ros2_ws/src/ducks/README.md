# Kandidatarbete EENX16 (Autonomous mobile robots)

### Get started setting up a git repository.


| Path               | Command                                                                          | Explanation                                                                          |
| :----------------- | :------------------------------------------------------------------------------- | :----------------------------------------------------------------------------------- |
| `<project_folder>` | `cd existing_repo`                                                               | Navigates into your local project repository folder.                                 |
| `<project_folder>` | `git remote add origin https://git.chalmers.se/ninuss/kandidatarbete-eenx16.git` | Links the local repository to the remote GitLab repository.            |
| `<project_folder>` | `git branch -M main`                                                             | Renames the default local branch to`main`.                                           |
| `<project_folder>` | `git push -uf origin main`                                                       | Force pushes (`-f`) and sets the upstream tracking (`-u`) to the remote main branch. |

## How to run the duck project

This guide shows how to set up and configure Docker and ROS2-workspace (`ros2_ws`),

### 1. Navigate to the project folder

```bash
cd drones_search/kandidatarbete-eenx16
```

### 2. Build and start the docker container

```bash
docker-compose up -d
```

### 3. Open a terminal inside the container (enter container)

```bash
docker exec -it drones_vs_ducks bash
```

### 4. Navigate to source directory

Manage packages and dependencies here

```bash
cd ros2_ws/src
```

### 5. Build individual packages

If python scripts have been changed. Be in: <root_folder>/ros2_ws/

```bash
colcon build --symlink-install
```

### 6. Source the workspace

```bash
source install/setup.bash
```

### 8. How to launch

The launch file spins up the subproject ducks.

```bash
ros2 launch ducks duck_system.launch.py
```

### 9. Echo topics

Open a new terminal, enter the container and source the workspace.
To echo and listen to the data flow:

````bash
ros2 topic echo /<topic>
````

### 10. Exit the container

```bash
exit
```

### 11. Architecture

Overview of all file names and their executables.

* **mocap_talker: Executable from mocap_publisher.py**:

  * Connects to qtm and extracts pose information, publishes on topic /duck_poses (includes every object from mocap, not just ducks)
* **nextpos_duckiebots: Executable from LifelongPBS.py**:

  * Calculates paths based on poses and intruder data.
* **planning_duckiebots: Executable from duck_planning.py**:

  * Merges poses (from /duck_poses) and next two nodes (from /nextpos) and publishes on /navigation
* **duck_control_listener: Executable from duck_control_node**:

  * Calculates paths for all AMRs based on data from /duck_poses and the intruder pos, publishes the next two nodes on /nextpos
* **intruder_test: Executable from intruder_pub.py**:

  * Extracts the intruder pos in the case of running tests without the drones (from /duck_poses), publishes on /mocap_intruder



#

# Streaming real-time data from Qualisys Motion Capture system

### Getting started.

### 1. Set up the QTM computer

Disconnect the ethernet cable and log in with student CID using wifi. Once logged in, turn off wifi before starting Quality track manager.

### 2. Hardware setup

A computer with two network interfaces is recommended to set up real-time streaming. If this solution isn't available a workaround is needed. The implementation used was a connected dongle with ethernet to QTM to get an additional network interface. An external router with a SIM card (not available) was used to assign IP addresses and send data to the mobile robots. Eduroam should not be used when sending data over the network.

### 3. Software setup

QTM laptop and a ROS2 compatible computer.

### 4. Real-time streaming

Use a SDK script and follow documentation from Qualisys on https://www.qualisys.com/my/qacademy/#!/
