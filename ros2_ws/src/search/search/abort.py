"""Takeoff-hover-land for one CF. Useful to validate hardware config."""

from crazyflie_py import Crazyswarm


TAKEOFF_DURATION = 2.5
HOVER_DURATION = 5.0


def main():
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper

    swarm = [drone for drone in swarm.allcfs.crazyflies]

    for drone in swarm:
        drone.land(targetHeight=0.04, duration=TAKEOFF_DURATION)


if __name__ == "__main__":
    main()
