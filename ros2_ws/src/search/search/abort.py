"""Takeoff-hover-land for one CF. Useful to validate hardware config."""

from crazyflie_py import Crazyswarm


TAKEOFF_DURATION = 2.5
HOVER_DURATION = 5.0


def main():
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper
    landing_pos = [[-1.0, 0.0, 1.0], [-0.5, 0.0, 1.0]]
    swarm = [drone for drone in swarm.allcfs.crazyflies]

    for drone in swarm:
        if drone.get_position()[2] > 0.2:
            drone.goTo(goal=landing_pos.pop(), yaw=0, duration=5.0)

    timeHelper.sleep(5.0)

    for drone in swarm:
        if drone.get_position()[2] > 0.2:
            drone.land(targetHeight=0.04, duration=TAKEOFF_DURATION)


if __name__ == "__main__":
    main()
