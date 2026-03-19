# from crazyflie_py import Crazyswarm

# Z = 0.8
# TAKEOFF_DURATION = 2.0
# LAND_DURATION = 2.0
# MOVE_DURATION_X = 2.5
# MOVE_DURATION_Y = 1.5
# PAUSE = 0.4

# def main():
#     swarm = Crazyswarm()
#     timeHelper = swarm.timeHelper
#     cf = swarm.allcfs.crazyflies[0]

#     # Bara första rutan: 0..1 , 0..1
#     # Vi håller oss innanför: 0.1 .. 0.9
#     path = [
#         (0.1, 0.1),
#         (0.9, 0.1),

#         (0.9, 0.3),
#         (0.1, 0.3),

#         (0.1, 0.5),
#         (0.9, 0.5),

#         (0.9, 0.7),
#         (0.1, 0.7),

#         (0.1, 0.9),
#         (0.9, 0.9),
#     ]

#     cf.takeoff(targetHeight=Z, duration=TAKEOFF_DURATION)
#     timeHelper.sleep(TAKEOFF_DURATION + 1.0)

#     # Gå först lugnt till första punkt
#     x0, y0 = path[0]
#     cf.goTo([x0, y0, Z], yaw=0.0, duration=3.0)
#     timeHelper.sleep(3.2)

#     # Flyg rad för rad
#     for i in range(1, len(path)):
#         x, y = path[i]
#         prev_x, prev_y = path[i - 1]

#         if x != prev_x:
#             duration = MOVE_DURATION_X   # horisontell rörelse
#         else:
#             duration = MOVE_DURATION_Y   # vertikal rörelse

#         cf.goTo([x, y, Z], yaw=0.0, duration=duration)
#         timeHelper.sleep(duration + PAUSE)

#     cf.land(targetHeight=0.04, duration=LAND_DURATION)
#     timeHelper.sleep(LAND_DURATION + 1.0)

# if __name__ == "__main__":
#     main()