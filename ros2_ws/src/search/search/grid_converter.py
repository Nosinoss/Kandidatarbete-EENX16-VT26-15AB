import json
import numpy as np
import matplotlib.pyplot as plt
import sys

sys.path.append("../../../src/uav_trajectories/scripts")
from generate_trajectory import generate_trajectory

### Conditional imports depending on if it is ran in docker container or from outside to test functionality
try:
    from search.node import Node
except ImportError:
    from node import Node


def construct_grid_dict_from_json(json_file: str) -> dict:
    grid_dict = {}
    with open(json_file, "r") as file:
        grid_dict = json.load(file)
        return grid_dict


class Lawn_mover_grid:
    def __init__(
        self, file_path: str = "ros2_ws/src/search/search/grids/points5.json"
    ) -> None:
        grid_dict = construct_grid_dict_from_json(file_path)

        self.horizontal = [[] for i in range(len(grid_dict))]
        self.vertical = [[] for i in range(len(grid_dict))]

        self.nodes = [
            [
                Node(
                    x=point["x"] * 0.001,
                    y=point["y"] * 0.001,
                    z=point["z"],
                    row=point["row"],
                    col=point["col"],
                )
                for point in region.values()
            ]
            for region in grid_dict.values()
        ]

        for region_index, node_list in enumerate(self.nodes):
            node_list_copy = node_list.copy()
            node_list_copy.sort(key=lambda x: x.row)

            row = []
            ref_row = 0

            while node_list_copy:
                node_list_copy.sort(key=lambda x: x.row)

                if node_list_copy[0].row == ref_row:
                    row.append(node_list_copy.pop(0))
                else:
                    if ref_row % 2 == 0:
                        for node in row:
                            self.horizontal[region_index].append(node)
                    else:
                        row.reverse()
                        for node in row:
                            self.horizontal[region_index].append(node)
                    row = []
                    ref_row += 1

        for region_index, node_list in enumerate(self.nodes):
            node_list_copy = node_list.copy()
            node_list_copy.sort(key=lambda x: x.col)

            row = []
            ref_col = 0

            while node_list_copy:
                node_list_copy.sort(key=lambda x: x.col)

                if node_list_copy[0].col == ref_col:
                    row.append(node_list_copy.pop(0))

                else:
                    if ref_col % 2 == 0:
                        for node in row:
                            self.vertical[region_index].append(node)
                    else:
                        row.reverse()
                        for node in row:
                            self.vertical[region_index].append(node)
                    row = []
                    ref_col += 1

    def get_search_pos_list(self, index: int) -> list[Node]:
        return self.horizontal[index]


class cube_grid:
    def __init__(self) -> None:
        # ONLY ONE QUADRANT NOW
        square = np.array([[0.0, -1.0], [0.0, 0.0], [-1.0, 0.0], [-1.0, -1.0]])

        min_x, min_y = square.min(axis=0)
        max_x, max_y = square.max(axis=0)

        spacing = 0.3  # IMPORTANT: keep it coarse for trajectory planning

        x = np.arange(min_x, max_x, spacing)
        y = np.arange(min_y, max_y, spacing)

        xx, yy = np.meshgrid(x, y)

        self.grid = np.column_stack([xx.ravel(), yy.ravel()])

    def get_search_pos_list(self):
        return self.grid

    def generate_trajectory_csv(
        self, output_file="data/cube_traj.csv", z=0.0, velocity=1.0, pieces=5
    ):
        # -----------------------------
        # Build lawnmower path (single quadrant only)
        # -----------------------------
        grid_sorted = self.grid[np.argsort(self.grid[:, 1])]

        rows = {}
        for p in grid_sorted:
            y_key = round(p[1], 3)
            rows.setdefault(y_key, []).append(p)

        all_waypoints = []
        direction = 1

        for y in sorted(rows.keys()):
            row = rows[y]

            row = sorted(row, key=lambda p: p[0], reverse=(direction == -1))

            for p in row:
                all_waypoints.append([p[0], p[1], z])

            direction *= -1

        all_waypoints = np.array(all_waypoints)

        # -----------------------------
        # Compute timestamps
        # -----------------------------
        times = [0.0]
        for i in range(1, len(all_waypoints)):
            dist = np.linalg.norm(all_waypoints[i] - all_waypoints[i - 1])
            times.append(times[-1] + dist / velocity)

        times = np.array(times)

        # -----------------------------
        # Build trajectory input for generator
        # -----------------------------
        yaw = np.zeros(len(all_waypoints))

        data = np.column_stack(
            [times, all_waypoints[:, 0], all_waypoints[:, 1], all_waypoints[:, 2], yaw]
        )

        # -----------------------------
        # Generate polynomial trajectory
        # -----------------------------
        traj = generate_trajectory(data, pieces)

        # -----------------------------
        # Save CSV (33-col, correct format)
        # -----------------------------
        traj.savecsv(output_file)

        print(f"[OK] Single-quadrant trajectory saved to {output_file}")


def main_lawnmover():
    "For testing that the grid maker is correct"
    try:
        g = Lawn_mover_grid(file_path="grids/points5.json")
    except FileNotFoundError:
        g = Lawn_mover_grid(file_path="/ws/src/search/search/grids/points5.json")
    print("hej", len(g.horizontal))
    print("hej", len(g.vertical))
    for nodes in g.horizontal:
        for node in nodes:
            print(node)
    for nodes in g.vertical:
        for node in nodes:
            print(node)


def main_square_grid():
    g = cube_grid()
    g.generate_trajectory_csv()


if __name__ == "__main__":
    main_square_grid()
