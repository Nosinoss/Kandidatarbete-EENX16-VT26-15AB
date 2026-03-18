import json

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

    def get_vertical_goto_list(self, drone_id: int) -> list[Node]:
        return self.vertical[drone_id]

    def get_horizontal_goto_list(self, drone_id: int) -> list[Node]:
        return self.horizontal[drone_id]

    def reverse_vertical_goto_list(self, drone_id: int) -> None:
        temp = self.vertical[drone_id]
        temp.reverse()
        self.vertical[drone_id] = temp

    def reverse_horizonal_goto_list(self, drone_id: int) -> None:
        temp = self.horizontal[drone_id]
        temp.reverse()
        self.horizontal[drone_id] = temp


def main():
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


if __name__ == "__main__":
    main()
