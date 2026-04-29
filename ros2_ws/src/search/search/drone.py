import sys
from pathlib import Path
from numpy import sqrt, array


sys.path.append("/ws/src/uav_trajectories/scripts")
from uav_trajectory import Trajectory
from crazyflie_py.crazyflie import Crazyflie, TimeHelper
from crazyflie_py import Crazyswarm
from search.vision_node import VisionNodeIRL


class Drone:
    def __init__(
        self,
        drone_id: int,
        drone: Crazyflie,
        swarm: Crazyswarm,
        timehelper: TimeHelper,
        rc_node: VisionNodeIRL,
        TIMESCALE=10.0,
    ) -> None:
        self.drone_id = drone_id
        self.drone = drone
        self.logger = swarm.allcfs.get_logger()
        self.timeHelper = timehelper
        self.TIMESCALE = TIMESCALE

        # Following logic
        self.rc_node = rc_node
        self.rc_car_last_known_pos = [0.0, 0.0, 0.0]
        self.rc_car_last_known_pos_timestamp = 0.0

        self.was_following = False
        self.ok_to_start_traj_time_stamp = timehelper.time()
        self.traj_not_interuppted = True

        # Traj reset logic
        self.traj_active = False
        self.traj_end_time = 0.0

    def goTo(self, goal) -> float:
        x, y, z = self.drone.get_position()
        g_x, g_y, g_z = self.start_pos
        time_factor = sqrt((x - g_x) ** 2 + (y - g_y) ** 2 + (z - g_z) ** 2)
        self.drone.goTo(goal=goal, yaw=0, duration=4.0 * time_factor, relative=False)
        self.ok_to_start_traj_time_stamp = (
            self.timeHelper.time() + 4.0 * time_factor + 0.25
        )
        return 4.0 * time_factor

    def takeoff(self, takeoff_height: float = 1.0) -> None:
        x, y, _ = self.drone.get_position()
        self.start_pos = [x, y, takeoff_height]
        self.drone.takeoff(targetHeight=takeoff_height, duration=4.0 * takeoff_height)
        self.ok_to_start_traj_time_stamp = self.timeHelper.time() + 4.0 * takeoff_height

    def land(self) -> None:
        current_height = self.drone.get_position()[2]
        self.drone.land(targetHeight=0.04, duration=4.0 * current_height)

    def upload_trajectory(self, traj_file_path: str) -> None:
        traj = Trajectory()
        traj.loadcsv(Path(__file__).parent / traj_file_path)
        self.trajectory = traj
        self.drone.uploadTrajectory(trajectoryId=0, pieceOffset=0, trajectory=traj)
        self.logger.info(
            f"Uploading traj to {self.drone} with id {self.drone_id}, duration: {traj.duration * self.TIMESCALE}"
        )

    def ok_to_start_traj(self, curr_time: float) -> bool:
        if self.ok_to_start_traj_time_stamp < curr_time:
            return True
        else:
            return False

    def start_traj(self, curr_time: float) -> None:
        if self.ok_to_start_traj(curr_time=curr_time):
            self.drone.startTrajectory(
                trajectoryId=0, timescale=self.TIMESCALE, reverse=False, relative=True
            )
            duration = (
                self.timeHelper.time() + self.trajectory.duration * self.TIMESCALE
            )

            self.ok_to_start_traj_time_stamp = duration
            self.traj_end_time = duration
            self.traj_active = True

    def follow_rc(self) -> None:
        self.was_following = True
        self.traj_active = False
        x, y, _ = self.rc_node.rc_car_pos
        self.rc_car_last_known_pos = [x, y, self.start_pos[2]]
        self.rc_car_last_known_pos_timestamp = self.timeHelper.time()
        self.drone.cmdPosition([x, y, self.start_pos[2]], yaw=0)

    def reset_after_following(self) -> None:
        self.was_following = False
        x, y, z = self.drone.get_position()
        g_x, g_y, g_z = self.start_pos
        time_factor = sqrt((x - g_x) ** 2 + (y - g_y) ** 2 + (z - g_z) ** 2)
        self.drone.notifySetpointsStop()
        self.drone.goTo(
            goal=self.start_pos, yaw=0, duration=4.0 * time_factor, relative=False
        )
        self.ok_to_start_traj_time_stamp = (
            self.timeHelper.time() + 4.0 * time_factor + 0.25
        )

    def reset_after_full_traj(self) -> None:
        self.traj_active = False
        x, y, z = self.drone.get_position()
        g_x, g_y, g_z = self.start_pos
        time_factor = sqrt((x - g_x) ** 2 + (y - g_y) ** 2 + (z - g_z) ** 2)
        self.drone.goTo(
            goal=self.start_pos, yaw=0, duration=4.0 * time_factor, relative=False
        )
        self.ok_to_start_traj_time_stamp = (
            self.timeHelper.time() + 4.0 * time_factor + 0.25
        )

    def hover_last_known_pos(self) -> None:
        self.drone.cmdPosition(self.rc_car_last_known_pos, yaw=0)
