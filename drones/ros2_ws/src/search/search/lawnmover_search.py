from numpy import sqrt
from crazyflie_py import Crazyswarm
from crazyflie_py.crazyflie import Crazyflie, TimeHelper
from search.grid_converter import Lawn_mover_grid


TAKEOFF_DURATION = 2.5
MOVE_DURATION = 1
THRESHOLD = 0.5


def main():
    swarm = Crazyswarm()
    timeHelper: TimeHelper = swarm.timeHelper

    drones: list[Crazyflie] = [drone for drone in swarm.allcfs.crazyflies]
    grid = Lawn_mover_grid(
        file_path=f"/ws/src/search/search/grids/points{str(len(drones))}.json"
    )

    needs_new_goto_pos = [True for drone in drones]
    drone_move_index = [0 for drone in drones]
    drones_current_goto_pos = {
        i: {"x": 0.0, "y": 0.0, "z": 0.0} for i in range(len(drones))
    }
    drones_current_pos = {i: {"x": 0.0, "y": 0.0, "z": 0.0} for i in range(len(drones))}

    for drone_id, drone in enumerate(drones):
        drone.takeoff(targetHeight=1.0, duration=TAKEOFF_DURATION)
        x, y, z = drone.get_position()
        drones_current_pos[drone_id]["x"] = x
        drones_current_pos[drone_id]["y"] = y
        drones_current_pos[drone_id]["z"] = z

    timeHelper.sleep(5.0)

    while True:
        for drone_id, drone in enumerate(drones):
            curr_drone_pos = drone.get_position()
            drones_current_pos[drone_id]["x"] = curr_drone_pos[0]
            drones_current_pos[drone_id]["y"] = curr_drone_pos[1]
            drones_current_pos[drone_id]["z"] = curr_drone_pos[2]

            if needs_new_goto_pos[drone_id]:
                new_goto_node = grid.get_horizontal_goto_list(drone_id)[
                    drone_move_index[drone_id]
                ]

                new_goto_pos = (new_goto_node.x, new_goto_node.y, new_goto_node.z)

                eu_distance = sqrt(
                    (curr_drone_pos[0] - new_goto_pos[0]) ** 2
                    + (curr_drone_pos[1] - new_goto_pos[1]) ** 2
                    + (curr_drone_pos[2] - new_goto_pos[2]) ** 2
                )

                drone.goTo(
                    goal=new_goto_pos, yaw=0, duration=MOVE_DURATION * eu_distance
                )
                drones_current_goto_pos[drone_id]["x"] = new_goto_pos[0]
                drones_current_goto_pos[drone_id]["y"] = new_goto_pos[1]
                drones_current_goto_pos[drone_id]["z"] = new_goto_pos[2]

                if drone_move_index[drone_id] + 1 < len(
                    grid.get_horizontal_goto_list(drone_id)
                ):
                    drone_move_index[drone_id] += 1
                else:
                    drone_move_index[drone_id] = 0
                    grid.reverse_horizonal_goto_list(drone_id)

                needs_new_goto_pos[drone_id] = False

            else:
                curr_goto_pos = drones_current_goto_pos[drone_id]
                distance_to_goto_pos = sqrt(
                    (curr_drone_pos[0] - curr_goto_pos["x"]) ** 2
                    + (curr_drone_pos[1] - curr_goto_pos["y"]) ** 2
                    + (curr_drone_pos[2] - curr_goto_pos["z"]) ** 2
                )
                if distance_to_goto_pos <= THRESHOLD:
                    drone_move_index[drone_id] = True

        timeHelper.sleep(1.0)

        print("------------------------------------------")
        print(f"Move_permission: {needs_new_goto_pos}")
        print(f"Goto_index: {drone_move_index}")
        print(f"Goto_position: {drones_current_goto_pos}")
        print(f"Curr_pos: {drones_current_pos}")


if __name__ == "__main__":
    main()
