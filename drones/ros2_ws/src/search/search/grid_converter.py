import json
from grid_maker import Node


def construct_grid_dict_from_json(json_file: str) -> dict:
    grid_dict = {}
    with open(json_file, "r") as file:
        grid_dict = json.load(file)
        return grid_dict


class Lawn_mover_grid:
    def __init__(self, file_path: str = "grids/points5.json") -> None:
        self.horizontal = []
        self.vertical = []

        grid_dict = construct_grid_dict_from_json(file_path)

        self.nodes = [
            [
                Node(
                    x=point["x"],
                    y=point["y"],
                    z=point["z"],
                    row=point["row"],
                    col=point["col"],
                )
                for point in region.values()
            ]
            for region in grid_dict.values()
        ]


def main():
    g = Lawn_mover_grid()
    for nodes in g.nodes:
        for node in nodes:
            print(node)


if __name__ == "__main__":
    main()
