from crazyflie_py import Crazyswarm
import sys

sys.path.append("/ws/src/uav_trajectories/scripts")
from crazyflie_py.crazyflie import Crazyflie
import uav_trajectory as ut


Z = 0.8
TAKEOFF_DURATION = 2.0
LAND_DURATION = 2.0


def main():
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper

    drones: list[Crazyflie] = swarm.allcfs.crazyflies

    # Ladda trajectory
    traj = ut.Trajectory()
    traj.loadcsv("/ws/src/search/search/data/cube_traj.csv")

    print("Trajectory duration:", traj.duration)

    start_points = [
        [0.0, -1.0, 1.0],
        [0.0, 0.0, 1.0],
        [-1.0, -1.0, 1.0],
        [-1.0, 0.0, 1.0],
    ]

    # Upload
    for drone in drones:
        drone.takeoff(targetHeight=1.0, duration=TAKEOFF_DURATION)

    timeHelper.sleep(TAKEOFF_DURATION + 0.5)

    for drone in drones:
        drone.goTo(goal=start_points.pop(), yaw=0, duration=5.0)

    timeHelper.sleep(7.5)

    for drone in drones:
        drone.uploadTrajectory(0, 0, trajectory=traj)

    for drone in drones:
        print(f"Starting trajectory for drone: {drone}")
        drone.startTrajectory(0, timescale=1.0, reverse=False, relative=True)

    timeHelper.sleep(traj.duration + 1.0)

    for drone in drones:
        drone.land(targetHeight=0.04, duration=LAND_DURATION)
    timeHelper.sleep(LAND_DURATION + 1.0)


if __name__ == "__main__":
    main()
