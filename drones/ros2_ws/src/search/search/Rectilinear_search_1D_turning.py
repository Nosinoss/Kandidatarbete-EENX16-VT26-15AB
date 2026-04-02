# # ==========================================================
# # Förbättring av sväningarna
# # =========================================================
from crazyflie_py import Crazyswarm
import sys
# rätt import för trajectory
import crazyflies_py.uav_trajectory as ut
# uav_trajectory.py ligger här
sys.path.append('/ws/uav_trajectories/scripts')
import uav_trajectory as ut

Z = 0.8
TAKEOFF_DURATION = 2.0
LAND_DURATION = 2.0


def main():
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper
    cf = swarm.allcfs.crazyflies[0]

    # Ladda trajectory
    traj = ut.Trajectory()
    traj.loadcsv("/ws/src/search/search/data/u_turn_traj.csv")

    print("Trajectory duration:", traj.duration)

    # Upload
    cf.uploadTrajectory(0, 0, traj)

    # Takeoff
    cf.takeoff(targetHeight=Z, duration=TAKEOFF_DURATION)
    timeHelper.sleep(TAKEOFF_DURATION + 1.0)

    # Gå till startpunkt (MYCKET viktigt)
    cf.goTo([0.10, 0.10, Z], yaw=0.0, duration=3.0)
    timeHelper.sleep(3.5)

    print("Starting trajectory...")

    # Start trajectory
    cf.startTrajectory(0, timescale=1.0, reverse=False, relative=False)

    timeHelper.sleep(traj.duration + 1.0)

    # Landa
    cf.land(targetHeight=0.04, duration=LAND_DURATION)
    timeHelper.sleep(LAND_DURATION + 1.0)


if __name__ == "__main__":
    main()