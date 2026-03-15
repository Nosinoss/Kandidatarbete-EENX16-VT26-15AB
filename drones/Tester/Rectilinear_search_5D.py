from crazyflie_py import Crazyswarm

Z = 1.0
TAKEOFF_DURATION = 2.0
LAND_DURATION = 2.0
MOVE_DURATION = 2.5
PAUSE = 0.3


def fly_path(cf, path, z, timeHelper):
    for x, y in path:
        cf.goTo([x, y, z], yaw=0.0, duration=MOVE_DURATION)
        timeHelper.sleep(MOVE_DURATION + PAUSE)


def main():
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper
    cfs = swarm.allcfs.crazyflies

    # Viktigt:
    # detta antar att ordningen blir:
    # [cf231, D2, D3, D4, D5]
    # om fel drönare flyger fel zon -> byt ordningen här
    cf231 = cfs[0]
    D2    = cfs[1]
    D3    = cfs[2]
    D4    = cfs[3]
    D5    = cfs[4]

    # Zoner / waypoints
    path_cf231 = [
        (0.1, 0.1), (0.9, 0.1),
        (0.9, 0.5), (0.1, 0.5),
        (0.1, 0.9), (0.9, 0.9),
    ]

    path_D5_zone1 = [
        (1.1, 0.1), (1.9, 0.1),
        (1.9, 0.5), (1.1, 0.5),
        (1.1, 0.9), (1.9, 0.9),
    ]

    path_D5_zone2 = [
        (1.1, 1.1), (1.9, 1.1),
        (1.9, 1.5), (1.1, 1.5),
        (1.1, 1.9), (1.9, 1.9),
    ]

    path_D3 = [
        (2.1, 0.1), (2.9, 0.1),
        (2.9, 0.5), (2.1, 0.5),
        (2.1, 0.9), (2.9, 0.9),
    ]

    path_D2 = [
        (2.1, 1.1), (2.9, 1.1),
        (2.9, 1.5), (2.1, 1.5),
        (2.1, 1.9), (2.9, 1.9),
    ]

    path_D4 = [
        (0.1, 1.1), (0.9, 1.1),
        (0.9, 1.5), (0.1, 1.5),
        (0.1, 1.9), (0.9, 1.9),
    ]

    # Ta av en i taget för mindre risk
    for cf in [cf231, D5, D3, D2, D4]:
        cf.takeoff(targetHeight=Z, duration=TAKEOFF_DURATION)
        timeHelper.sleep(1.0)

    timeHelper.sleep(TAKEOFF_DURATION)

    # Flyg sökning
    fly_path(cf231, path_cf231, Z, timeHelper)
    fly_path(D3, path_D3, Z, timeHelper)
    fly_path(D2, path_D2, Z, timeHelper)
    fly_path(D4, path_D4, Z, timeHelper)

    # D5 har två zoner
    fly_path(D5, path_D5_zone1, Z, timeHelper)
    fly_path(D5, path_D5_zone2, Z, timeHelper)

    # Landa en i taget
    for cf in [cf231, D5, D3, D2, D4]:
        cf.land(targetHeight=0.04, duration=LAND_DURATION)
        timeHelper.sleep(0.5)

    timeHelper.sleep(LAND_DURATION + 1.0)


if __name__ == "__main__":
    main()