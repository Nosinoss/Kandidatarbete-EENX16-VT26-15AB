from crazyflie_py import Crazyswarm
from crazyflie_py.crazyflie import Crazyflie, TimeHelper
from search.grid_converter import Lawn_mover_grid
from search.drone import Drone


def main():
    swarm = Crazyswarm()
    timeHelper: TimeHelper = swarm.timeHelper
    crazyflie_objects: list[Crazyflie] = swarm.allcfs.crazyflies
    swarm.allcfs.setParam("colAv.enable", 1)

    grid = Lawn_mover_grid(
        file_path=f"/ws/src/search/search/grids/points{str(len(crazyflie_objects))}.json"
    )
    drones = [
        Drone(
            drone_id=i, drone=drone, timeHelper=timeHelper, grid=grid, enviroment="real"
        )
        for i, drone in enumerate(crazyflie_objects)
    ]

    for drone in drones:
        timeHelper.sleep(3)
        drone.arm_and_takeoff()

    timeHelper.sleep(5)

    while True:
        for drone in drones:
            drone.goto_next()


if __name__ == "__main__":
    main()
