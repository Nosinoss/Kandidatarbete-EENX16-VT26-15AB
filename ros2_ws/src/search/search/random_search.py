from numpy import sqrt
from crazyflie_py import Crazyswarm
from crazyflie_py.crazyflie import Crazyflie
from search.grid_converter import construct_grid_from_json
from random import randint

TAKEOFF_DURATION = 2.5
MOVE_DURATION = 1


def main():
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper

    drones: list[Crazyflie] = [drone for drone in swarm.allcfs.crazyflies]
    grid = construct_grid_from_json(f"/ws/src/search/search/grids/points{str(len(drones))}.json")

    for drone in drones:
        drone.takeoff(targetHeight=1.0, duration=TAKEOFF_DURATION)

    timeHelper.sleep(5.0)

    while True:
        max_move_time = 0
        for i, drone in enumerate(drones):
            quadrant = grid[i]
            index = randint(0, len(quadrant) - 1)
            x, y = quadrant[index].x, quadrant[index].y
            normalized_move_time = sqrt((x**2 + y**2)) * MOVE_DURATION
            if normalized_move_time > max_move_time:
                max_move_time = normalized_move_time

            drone.goTo(goal=(x, y, 1.0), yaw=0, duration=normalized_move_time)
        timeHelper.sleep(max_move_time + 0.25)


if __name__ == "__main__":
    main()
