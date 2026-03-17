import json


class Node:
    """
    Node class that will store potential data like unvisited, etc etc
    x and y should be integers with their accuracy in the milimieters, aka 1 meter would be x=1000 etc etc.
    """

    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

        self.visited = False


def construct_grid_from_json(json_file: str = "grids/points5.json") -> list[list[Node]]:
    grid_dict = {}
    with open(json_file, "r") as file:
        grid_dict = json.load(file)
        return [
            [
                Node(point["x"] * 0.001, point["y"] * 0.001)
                for point in quadrant.values()
            ]
            for quadrant in grid_dict.values()
        ]
