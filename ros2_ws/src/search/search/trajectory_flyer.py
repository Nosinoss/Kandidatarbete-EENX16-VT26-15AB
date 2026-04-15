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

    traj = Trajectory()
    traj.loadcsv(Path(__file__).parent / "data/lissajous.csv")

    rc_info = MinimalSubscriber()
    executor = rclpy.executors.MultiThreadedExecutor()
    executor.add_node(rc_info)
    executor_thread = Thread(name="rc_infoD", target=executor.spin, daemon=True)
    executor_thread.start()

    start_positions = [
        [-1.0, 1.0, 1.0],
        [1.0, 1.0, 1.0],
        [-1.0, -1.0, 1.0],
        [1.0, -1.0, 1.0],
    ]
    try:
        for drone in drones:
            drone.uploadTrajectory(trajectoryId=0, pieceOffset=0, trajectory=traj)
        swarm.allcfs.get_logger().info(
            f"Trajectory duration: {traj.duration * TIMESCALE}"
        )
        timeHelper.sleep(5.0)

        for drone in drones:
            drone.takeoff(targetHeight=1.0, duration=2.5)

        timeHelper.sleep(4.0)

        for drone in drones:
            drone.goTo(start_positions.pop(0), duration=4.0, yaw=0)

        timeHelper.sleep(30)

        fly_reversed = False
        while True:
            for drone in drones:
                drone.startTrajectory(
                    trajectoryId=0,
                    timescale=TIMESCALE,
                    reverse=fly_reversed,
                    relative=True,
                )
            timeHelper.sleep(traj.duration * TIMESCALE + 2.0)
            fly_reversed = not fly_reversed
            timeHelper.sleep(5.0)
            swarm.allcfs.get_logger().info("Drones flying in reverse now")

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
        executor.shutdown()
        executor_thread.join()
        rc_info.destroy_node()


if __name__ == "__main__":
    main()
