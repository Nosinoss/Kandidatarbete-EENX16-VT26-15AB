from crazyflie_py import Crazyswarm

Z = 0.8
TAKEOFF_DURATION = 2.0
LAND_DURATION = 2.0
MOVE_DURATION_X = 2.5
MOVE_DURATION_Y = 1.5
PAUSE = 0.4


def fly_paths_together(drone_paths, z, timeHelper):
    max_len = max(len(path) for _, path in drone_paths)

    for i in range(max_len):
        longest_duration = 0.0

        for cf, path in drone_paths:
            if i < len(path):
                x, y = path[i]

                if i == 0:
                    duration = 3.0
                else:
                    prev_x, prev_y = path[i - 1]
                    if x != prev_x:
                        duration = MOVE_DURATION_X
                    else:
                        duration = MOVE_DURATION_Y

                cf.goTo([x, y, z], yaw=0.0, duration=duration)
                if duration > longest_duration:
                    longest_duration = duration

        timeHelper.sleep(longest_duration + PAUSE)


def main():
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper
    cfs = swarm.allcfs.crazyflies

    cf231 = cfs[0]
    D4 = cfs[1]   

    # Ruta 1: nere vänster
    path_cf231 = [
        (0.1, 0.1), (0.9, 0.1),
        (0.9, 0.3), (0.1, 0.3),
        (0.1, 0.5), (0.9, 0.5),
        (0.9, 0.7), (0.1, 0.7),
        (0.1, 0.9), (0.9, 0.9),
    ]

    # Ruta ovanför: uppe vänster
    path_D4 = [
        (0.1, 1.1), (0.9, 1.1),
        (0.9, 1.3), (0.1, 1.3),
        (0.1, 1.5), (0.9, 1.5),
        (0.9, 1.7), (0.1, 1.7),
        (0.1, 1.9), (0.9, 1.9),
    ]

    # Takeoff båda samtidigt
    cf231.takeoff(targetHeight=Z, duration=TAKEOFF_DURATION)
    D4.takeoff(targetHeight=Z, duration=TAKEOFF_DURATION)
    timeHelper.sleep(TAKEOFF_DURATION + 1.0)

    # Flyg båda samtidigt
    drone_paths = [
        (cf231, path_cf231),
        (D4, path_D4),
    ]
    fly_paths_together(drone_paths, Z, timeHelper)

    # Landa båda samtidigt
    cf231.land(targetHeight=0.04, duration=LAND_DURATION)
    D4.land(targetHeight=0.04, duration=LAND_DURATION)
    timeHelper.sleep(LAND_DURATION + 1.0)


if __name__ == "__main__":
    main()