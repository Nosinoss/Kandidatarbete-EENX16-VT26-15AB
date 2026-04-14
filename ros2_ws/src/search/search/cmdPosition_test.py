import sys
from pathlib import Path

# Trajectory loading and manipulation files
sys.path.append("/ws/src/uav_trajectories/scripts")
from uav_trajectory import Trajectory

# Needed for Ros2 multithreaded node executor of almas subscriber node, with my added publishing
import rclpy
from threading import Thread
from search.rc_car_position_subscriber import MinimalSubscriber

# Standard crazyflie imports
from crazyflie_py import Crazyswarm, crazyflie

TIMESCALE = 1.0


def main():
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper
    drones: list[crazyflie.Crazyflie] = swarm.allcfs.crazyflies

    start_positions = [
        [-2.0, 0.0, 1.0],
        [1.0, 1.0, 1.0],
        [-1.0, -1.0, 1.0],
        [1.0, -1.0, 1.0],
    ]
    try:
        for drone in drones:
            drone.takeoff(targetHeight=1.0, duration=2.5)

        timeHelper.sleep(4.0)

        while True:
            for i, drone in enumerate(drones):
                drone.cmdPosition(start_positions[i], yaw=0)
                start_positions[i][0] += 0.001
            timeHelper.sleep(0.1)
    except:
        print(
            "\n--------------------------Landing all drones--------------------------"
        )

        for drone in drones:
            print(f"Landing: {drone}")
            drone.land(targetHeight=0.04, duration=4)

        print(
            "\n---------------------All drones should be landing---------------------"
        )
    finally:
        pass


if __name__ == "__main__":
    main()
