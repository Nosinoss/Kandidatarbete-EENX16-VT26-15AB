from crazyflie_py.crazyflie import Crazyflie, TimeHelper
from numpy import sqrt


class Drone:
    def __init__(
        self,
        drone_id: int,
        drone: Crazyflie,
        timeHelper: TimeHelper,
        grid,
        enviroment: str = "sim",  # sim is default mode, if "real", assume running in real world
        MOVE_DURATION: float = 1.0,
        TAKEOFF__AND_LAND_DURATION: float = 2.5,
        THRESHOLD: float = 0.1,  # 1 dm euclidian distace threshold for giving new position, might need tweaking
    ) -> None:
        self.drone = drone
        self.timeHelper = timeHelper
        self.drone_id = drone_id

        self.run_env = enviroment
        self.move_duration = MOVE_DURATION
        self.takeoff_land_duration = TAKEOFF__AND_LAND_DURATION
        self.threshold = THRESHOLD

        self.goto_index = 0
        self.go_to_pos = (0, 0, 0)
        self.new_goto_pos_ok = True
        self.last_goto_time_stamp = timeHelper.time()
        self.estimated_arrival_time = 0
        self.first_move = True

        self.search_pattern = grid.get_search_pos_list(drone_id)

    def arm_and_takeoff(self, takeoff_height: float = 1.0) -> None:
        self.drone.takeoff(
            targetHeight=takeoff_height, duration=self.takeoff_land_duration
        )
        self.last_goto_time_stamp = self.timeHelper.time()
        self.estimated_arrival_time = (
            self.timeHelper.time() + self.takeoff_land_duration
        )

    def land(self) -> None:
        self.drone.land(targetHeight=0.04, duration=self.takeoff_land_duration)

    def goto_next(self) -> None:
        if self.timeHelper.time() < self.estimated_arrival_time:
            return
        if self.first_move:
            extra_time = 8.0
            self.first_move = 0
        else:
            extra_time = 0

        node = self.search_pattern[self.goto_index]
        goal = (node.x, node.y, node.z)
        self.go_to_pos = goal

        self.drone.goTo(goal=goal, yaw=0, duration=self.move_duration + extra_time)
        self.last_goto_time_stamp = self.timeHelper.time()
        self.estimated_arrival_time = (
            self.timeHelper.time() + self.move_duration + extra_time
        )

        if self.goto_index < len(self.search_pattern) - 1:
            self.goto_index += 1
        else:
            temp = self.search_pattern
            temp.reverse()
            self.search_pattern = temp
            self.goto_index = 0
