from numpy import sqrt
from crazyflie_py import Crazyswarm
from crazyflie_py.crazyflie import Crazyflie, TimeHelper
from search.grid_converter import construct_grid_from_json

TAKEOFF_DURATION = 2.5
MOVE_DURATION = 1

INITAL_POS_REACHED_LOCK = []


def main():
    swarm = Crazyswarm()
    timeHelper: TimeHelper = swarm.timeHelper

    drones: list[Crazyflie] = [drone for drone in swarm.allcfs.crazyflies]
    grid = construct_grid_from_json(
        f"/ws/src/search/search/grids/points{str(len(drones))}.json"
    )

    # Takeoff and move to start position
    time_to_align = 0

    for drone_id, drone in enumerate(drones):
        drone.takeoff(targetHeight=1.0, duration=TAKEOFF_DURATION)
        inital_x, initial_y, initial_z = drone.get_position()

        euclidian_distance = sqrt(
            (grid[drone_id][0].x - inital_x) ** 2
            + (grid[drone_id][0].y - initial_y) ** 2
        )
        move_time = MOVE_DURATION * euclidian_distance

        if move_time > time_to_align:
            time_to_align = move_time

        drone.goTo(
            goal=(grid[drone_id][0].x, grid[drone_id][0].y, 1.0),
            yaw=0,
            duration=MOVE_DURATION * euclidian_distance,
        )

    timeHelper.sleep(time_to_align)

    print(f"All drones alinged")


if __name__ == "__main__":
    main()
