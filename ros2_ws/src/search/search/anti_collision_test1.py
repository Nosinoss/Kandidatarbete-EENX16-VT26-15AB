# from crazyflie_py import Crazyswarm
# import numpy as np

# Z = 0.8
# TAKEOFF_DURATION = 2.0
# LAND_DURATION = 2.0

# DT = 0.45            # längre steg, mindre spam av goTo
# BASE_STEP = 0.14     # max xy-steg per iteration
# SAFE_DIST = 0.45     # börja undvika tidigare
# HARD_DIST = 0.28     # hård undvikning nära kollision
# GOAL_TOL = 0.10      # mål räknas nått lite tidigare

# K_GOAL = 0.9
# K_REP = 2.6          # starkare repulsion
# K_SIDE = 1.2         # sidestep/rondell
# ESCAPE_Y = 0.18      # extra y-avvikelse vid deadlock


# def get_pos(cf):
#     pos_attr = cf.position
#     if isinstance(pos_attr, (list, tuple, np.ndarray)):
#         return np.array(pos_attr, dtype=float)
#     return np.array(pos_attr(), dtype=float)


# def normalize(v):
#     n = np.linalg.norm(v)
#     if n < 1e-9:
#         return np.zeros(3)
#     return v / n


# def limit_xy(v, max_norm):
#     xy = np.array([v[0], v[1], 0.0], dtype=float)
#     n = np.linalg.norm(xy[:2])
#     if n > max_norm:
#         xy[:2] = xy[:2] / n * max_norm
#     return xy


# def main():
#     swarm = Crazyswarm()
#     timeHelper = swarm.timeHelper
#     cfs = swarm.allcfs.crazyflies

#     cf1 = cfs[0]
#     cf2 = cfs[1]

#     # mål: byt plats
#     goal1 = np.array([0.8, 0.5, Z], dtype=float)
#     goal2 = np.array([0.2, 0.5, Z], dtype=float)

#     swarm.allcfs.takeoff(targetHeight=Z, duration=TAKEOFF_DURATION)
#     timeHelper.sleep(TAKEOFF_DURATION + 1.0)

#     # stabilisera på aktuell xy först
#     p1 = get_pos(cf1)
#     p2 = get_pos(cf2)

#     cf1.goTo([p1[0], p1[1], Z], yaw=0.0, duration=2.0)
#     cf2.goTo([p2[0], p2[1], Z], yaw=0.0, duration=2.0)
#     timeHelper.sleep(2.5)

#     for _ in range(120):
#         p1 = get_pos(cf1)
#         p2 = get_pos(cf2)

#         # klart?
#         done1 = np.linalg.norm(goal1[:2] - p1[:2]) < GOAL_TOL
#         done2 = np.linalg.norm(goal2[:2] - p2[:2]) < GOAL_TOL
#         if done1 and done2:
#             break

#         # måltermer
#         v1_goal = K_GOAL * np.array([goal1[0] - p1[0], goal1[1] - p1[1], 0.0])
#         v2_goal = K_GOAL * np.array([goal2[0] - p2[0], goal2[1] - p2[1], 0.0])

#         # relativ geometri
#         diff = p1 - p2
#         dist = np.linalg.norm(diff[:2])

#         v1 = v1_goal.copy()
#         v2 = v2_goal.copy()

#         if dist < SAFE_DIST:
#             away12 = normalize(np.array([diff[0], diff[1], 0.0]))
#             away21 = -away12

#             # stark repulsion
#             rep_mag = K_REP * (SAFE_DIST - dist)
#             v1 += rep_mag * away12
#             v2 += rep_mag * away21

#             # sidestep med fast riktning så de går runt varandra
#             tangent = np.array([-away12[1], away12[0], 0.0])
#             v1 += K_SIDE * tangent
#             v2 -= K_SIDE * tangent

#             # deadlock escape när de är väldigt nära
#             if dist < HARD_DIST:
#                 v1 += np.array([0.0,  ESCAPE_Y, 0.0])
#                 v2 += np.array([0.0, -ESCAPE_Y, 0.0])

#         # begränsa steg
#         step1 = limit_xy(v1, BASE_STEP)
#         step2 = limit_xy(v2, BASE_STEP)

#         # om en redan är framme, låt den stå still i xy
#         if done1:
#             step1 = np.zeros(3)
#         if done2:
#             step2 = np.zeros(3)

#         next1 = np.array([p1[0] + step1[0], p1[1] + step1[1], Z])
#         next2 = np.array([p2[0] + step2[0], p2[1] + step2[1], Z])

#         cf1.goTo(next1, yaw=0.0, duration=DT)
#         cf2.goTo(next2, yaw=0.0, duration=DT)

#         timeHelper.sleep(DT)

#     # separerad landning
#     cf1.land(targetHeight=0.04, duration=LAND_DURATION)
#     timeHelper.sleep(1.0)

#     cf2.goTo([0.5, 1.0, Z], yaw=0.0, duration=1.8)
#     timeHelper.sleep(2.0)
#     cf2.land(targetHeight=0.04, duration=LAND_DURATION)
#     timeHelper.sleep(LAND_DURATION + 0.5)


# if __name__ == "__main__":

#     main()
from crazyflie_py import Crazyswarm

TAKEOFF_DURATION = 2.0
LAND_DURATION = 2.0
PAUSE = 0.4

def main():
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper
    D1 = swarm.allcfs.crazyflies[0]
    D2 = swarm.allcfs.crazyflies[1]

    D1.takeoff(targetHeight=1.5, duration=TAKEOFF_DURATION)
    D2.takeoff(targetHeight=0.75, duration=TAKEOFF_DURATION)
    timeHelper.sleep(TAKEOFF_DURATION + 1.0) 
    
    D1.goTo([0.1, 0.1, 1.5], yaw=0.0, duration=3.0)
    D2.goTo([-1.1, 0.1, 0.75], yaw=0.0, duration=3.0)
    timeHelper.sleep(3.0 + PAUSE)

    D1.goTo([-1.1, 0.1, 1.5], yaw=0.0, duration=3.0)
    D2.goTo([0.1, 0.1, 0.75], yaw=0.0, duration=3.0)
    timeHelper.sleep(3.0 + PAUSE)

    D1.land(targetHeight=0.04, duration=LAND_DURATION)
    D2.land(targetHeight=0.04, duration=LAND_DURATION)
    timeHelper.sleep(LAND_DURATION + 1.0)
if __name__ == "__main__":
    main()