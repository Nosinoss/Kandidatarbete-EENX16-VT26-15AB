import sys
from pathlib import Path

# Trajectory loading and manipulation files
sys.path.append("/ws/src/uav_trajectories/scripts")
from uav_trajectory import Trajectory

# Needed for Ros2 multithreaded node executor of almas subscriber node, with my added publishing
import rclpy
from threading import Thread
from search.vision_node import getNode

# Standard crazyflie imports
from crazyflie_py import Crazyswarm, crazyflie

TIMESCALE = 1.0


def main():
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper
    drones: list[crazyflie.Crazyflie] = swarm.allcfs.crazyflies

    rc_info = getNode()
    executor = rclpy.executors.MultiThreadedExecutor()
    executor.add_node(rc_info)
    executor_thread = Thread(name="rc_infoD", target=executor.spin, daemon=True)
    executor_thread.start()

    try:
        swarm.input.waitUntilButtonPressed()

        for drone in drones:
            drone.takeoff(targetHeight=1.0, duration=2.5)

        timeHelper.sleep(4.0)
        timestamp = timeHelper.time()

        while timeHelper.time() < timestamp + 20:
            for i, drone in enumerate(drones):
                x, y, z = zip(rc_info.rc_car_pos)
                drone.cmdPosition([x, y, 1.0], yaw=0)
            timeHelper.sleep(0.1)

    except KeyboardInterrupt:
        print(
            "\n--------------------------Landing all drones--------------------------"
        )
        for drone in drones:
            print(f"Landing: {drone}")
            drone.notifySetpointsStop()
            drone.land(targetHeight=0.04, duration=4)

        print(
            "\n---------------------All drones should be landing---------------------"
        )
    finally:
        executor.shutdown()
        executor_thread.join()
        rc_info.destroy_node()


if __name__ == "__main__":
    main()
