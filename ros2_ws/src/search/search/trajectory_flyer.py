# Needed for Ros2 multithreaded node executor of almas subscriber node, with my added publishing
import rclpy
from threading import Thread
from search.vision_node import getNode
from search.drone import Drone

# Standard crazyflie imports
from crazyflie_py import Crazyswarm, crazyflie

TIMESCALE = 10.0


def main():
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper
    allcfs = swarm.allcfs

    rc_info = getNode()
    executor = rclpy.executors.MultiThreadedExecutor()
    executor.add_node(rc_info)
    executor_thread = Thread(name="rc_infoD", target=executor.spin, daemon=True)
    executor_thread.start()

    drones = [
        Drone(
            drone_id=i,
            drone=cf,
            swarm=swarm,
            timehelper=timeHelper,
            rc_node=rc_info,
            TIMESCALE=5.0,
        )
        for i, cf in enumerate(swarm.allcfs.crazyflies)
    ]

    for drone in drones:
        print(f"Uploading to: {drone.drone.prefix}")
        drone.upload_trajectory("data/lissajous.csv")

    print("Waiting to be unleashed")
    swarm.input.waitUntilButtonPressed()
    timeHelper.sleep(1.0)

    for drone in drones:
        drone.takeoff(takeoff_height=0.6)

    while True:
        # check if keypresed, then break if it is
        if swarm.input.checkIfAnyButtonIsPressed():
            print("Keypress detected: ", timeHelper.time())
            break

        for drone in drones:
            curr_time = timeHelper.time()

            if drone.rc_node.finder in drone.drone.prefix:
                drone.follow_rc()

            elif (
                drone.was_following
                and drone.rc_car_last_known_pos_timestamp + 2.0 > curr_time
            ):
                drone.hover_last_known_pos()

            elif drone.was_following:
                drone.reset_after_following()

            elif drone.traj_active and curr_time > drone.traj_end_time:
                drone.reset_after_full_traj()
            else:
                drone.start_traj(curr_time=curr_time)

    longest_time = 0
    for drone in drones:
        time = drone.goTo(drone.start_pos)
        if time > longest_time:
            longest_time = time

    timeHelper.sleep(longest_time + 0.5)
    allcfs.land(targetHeight=0.06, duration=3.0)

    executor.shutdown()
    executor_thread.join()
    rc_info.destroy_node()


if __name__ == "__main__":
    main()
