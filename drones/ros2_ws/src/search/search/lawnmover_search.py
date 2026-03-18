from crazyflie_py import Crazyswarm
from crazyflie_py.crazyflie import Crazyflie, TimeHelper
from search.grid_converter import Lawn_mover_grid


TAKEOFF_DURATION = 2.5
MOVE_DURATION = 0.5
THRESHOLD = 0.5


class Drone:
    def __init__(
        self,
        drone_id: int,
        drone: Crazyflie,
        timeHelper: TimeHelper,
        search_grid: Lawn_mover_grid,
    ) -> None:
        self.drone = drone
        self.timeHelper = timeHelper
        self.drone_id = drone_id
        self.curr_position = drone.get_position()

        self.goto_index = 0
        self.go_to_pos = (0, 0, 0)
        self.last_goto_time_stamp = timeHelper.time()
        self.new_goto_pos_ok = True
        self.search_pattern = search_grid.get_horizontal_goto_list(drone_id)

    def go_to_next(self, extra_time=0) -> None:
        if self.goto_index < len(self.search_pattern):
            self.goto_index += 1
        else:
            temp = self.search_pattern
            temp.reverse()
            self.search_pattern = temp
            self.goto_index = 0

        node = self.search_pattern[self.goto_index]
        goal = (node.x, node.y, node.z)
        self.go_to_pos

        self.drone.goTo(goal=goal, yaw=0, duration=(MOVE_DURATION + extra_time))
        self.last_goto_time_stamp = self.timeHelper.time()

    def move_drone(self, curr_time, first_move=False) -> None:
        if first_move:
            self.go_to_next(10)
        if self.last_goto_time_stamp + MOVE_DURATION < curr_time:
            self.go_to_next()

    def takeoff(self) -> None:
        self.drone.takeoff(targetHeight=1.0, duration=TAKEOFF_DURATION)


def main():
    swarm = Crazyswarm()
    timeHelper: TimeHelper = swarm.timeHelper
    crazyflie_objects = swarm.allcfs.crazyflies
    grid = Lawn_mover_grid(
        file_path=f"/ws/src/search/search/grids/points{str(len(crazyflie_objects))}.json"
    )
    drones = [
        Drone(
            drone_id=i,
            drone=drone,
            timeHelper=timeHelper,
            search_grid=grid,
        )
        for i, drone in enumerate(crazyflie_objects)
    ]

    for drone in drones:
        drone.takeoff()
        timeHelper.sleep(5)
        drone.move_drone(curr_time=timeHelper.time(), first_move=True)

    timeHelper.sleep(20.0)

    while True:
        for drone in drones:
            drone.move_drone(curr_time=timeHelper.time())


if __name__ == "__main__":
    main()
