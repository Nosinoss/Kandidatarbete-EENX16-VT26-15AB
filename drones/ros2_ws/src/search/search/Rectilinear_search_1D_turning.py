# # ==========================================================
# # Förbättring av sväningarna
# # =========================================================
# # from crazyflie_py import Crazyswarm

# # Z = 0.8
# # TAKEOFF_DURATION = 2.0
# # LAND_DURATION = 2.0

# # Tid för långa/korta sträckor
# # DURATION_X = 2.5   # horisontell rad
# # DURATION_Y = 1.2   # vertikal rad-byte
# # DURATION_TURN = 1.0  # överlappande sväng-kommando vid hörn

# # def main():
# #     swarm = Crazyswarm()
# #     timeHelper = swarm.timeHelper
# #     cf = swarm.allcfs.crazyflies[0]

# #     path = [
# #         (0.1, 0.1),
# #         (0.9, 0.1),
# #         (0.9, 0.3),
# #         (0.1, 0.3),
# #         (0.1, 0.5),
# #         (0.9, 0.5),
# #         (0.9, 0.7),
# #         (0.1, 0.7),
# #         (0.1, 0.9),
# #         (0.9, 0.9),
# #     ]

# #     cf.takeoff(targetHeight=Z, duration=TAKEOFF_DURATION)
# #     timeHelper.sleep(TAKEOFF_DURATION + 1.0)

# #     Flyg till startpunkten
# #     x0, y0 = path[0]
# #     cf.goTo([x0, y0, Z], yaw=0.0, duration=3.0)
# #     timeHelper.sleep(3.2)

# #     for i in range(1, len(path)):
# #         x,  y  = path[i]
# #         px, py = path[i - 1]

# #         is_horizontal = x != px

# #         if is_horizontal:
# #             duration = DURATION_X
# #         else:
# #             duration = DURATION_Y

# #         cf.goTo([x, y, Z], yaw=0.0, duration=duration)

# #         if i < len(path) - 1:
# #             Nästa punkt kolla om det är ett hörn
# #             nx, ny = path[i + 1]
# #             next_is_horizontal = nx != x

# #             if next_is_horizontal != is_horizontal:
# #                 Hörn: skicka nästa kommando tidigt för överlappande sväng
# #                 timeHelper.sleep(duration * 0.72)
# #             else:
# #                 Rak fortsättning: vänta normalt
# #                 timeHelper.sleep(duration + 0.2)
# #         else:
# #             Sista punkten: vänta tills drönaren är klar
# #             timeHelper.sleep(duration + 0.5)

# #     cf.land(targetHeight=0.04, duration=LAND_DURATION)
# #     timeHelper.sleep(LAND_DURATION + 1.0)

# # if __name__ == "__main__":
# #     main()


# # ====================================================
# from crazyflie_py import Crazyswarm
# import sys

# # rätt import för trajectory
# import crazyflies_py.uav_trajectory as ut
from crazyflie_py import Crazyswarm
import sys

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