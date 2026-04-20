import enum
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

TIMESCALE = 10.0


def main():
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper
    drones: list[crazyflie.Crazyflie] = swarm.allcfs.crazyflies

    traj = Trajectory()
    traj.loadcsv(Path(__file__).parent / "data/lissajous.csv")

    # Rc_car info node starting
    rc_info = getNode()
    executor = rclpy.executors.MultiThreadedExecutor()
    executor.add_node(rc_info)
    executor_thread = Thread(name="rc_infoD", target=executor.spin, daemon=True)
    executor_thread.start()

    start_pos = []
    drone_timestamps = [0.0] * len(drones)
    restart_traj = [False] * len(drones)
    was_following = [False] * len(drones)

    for drone in drones:
        x, y, _ = drone.get_position()
        start_pos.append([x, y, 1.0])

    try:
        for drone in drones:
            drone.uploadTrajectory(trajectoryId=0, pieceOffset=0, trajectory=traj)
        swarm.allcfs.get_logger().info(
            f"Trajectory duration: {traj.duration * TIMESCALE}"
        )
        print("Waiting to be unleashed")
        swarm.input.waitUntilButtonPressed()
        timeHelper.sleep(2.5)

        for drone in drones:
            drone.takeoff(targetHeight=1.0, duration=2.5)

        timeHelper.sleep(3.0)
        # Start initial trajectories
        for drone_id, drone in enumerate(drones):
            drone.startTrajectory(
                trajectoryId=0,
                timescale=TIMESCALE,
                reverse=False,
                relative=True,
            )
            drone_timestamps[drone_id] = traj.duration * TIMESCALE + timeHelper.time()

        while True:
            for drone_id, drone in enumerate(drones):
                if rc_info.is_visible:
                    print("Visible logic", timeHelper.time())
                    x, y, _ = rc_info.rc_car_pos
                    drone.cmdPosition([x, y, 1.0], yaw=0)
                    drone_timestamps[drone_id] = timeHelper.time()
                    was_following[drone_id] = True

                elif was_following[drone_id]:
                    print(
                        "was following logic, resetting notifySetpointsStop",
                        timeHelper.time(),
                    )
                    drone.notifySetpointsStop()
                    was_following[drone_id] = False
                    drone_timestamps[drone_id] = timeHelper.time() + 0.1

                elif (
                    restart_traj[drone_id]
                    and drone_timestamps[drone_id] < timeHelper.time()
                ):
                    print("Restating traj", timeHelper.time())
                    drone.startTrajectory(
                        trajectoryId=0,
                        timescale=TIMESCALE,
                        reverse=False,
                        relative=True,
                    )
                    restart_traj[drone_id] = False
                    drone_timestamps[drone_id] = (
                        traj.duration * TIMESCALE + timeHelper.time()
                    )

                elif drone_timestamps[drone_id] < timeHelper.time():
                    print("goTo has been sent", timeHelper.time())
                    drone.goTo(goal=start_pos[drone_id], duration=5.0, yaw=0)
                    drone_timestamps[drone_id] = timeHelper.time() + 5.0
                    restart_traj[drone_id] = True

    except KeyboardInterrupt:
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
