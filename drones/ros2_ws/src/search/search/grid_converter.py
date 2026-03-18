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

        for node_list in self.nodes:
            node_list_copy = node_list.copy()
            node_list_copy.sort(key=lambda x: x.row)

            row = []
            ref_row = 0

            while node_list_copy:
                node_list_copy.sort(key=lambda x: x.row)

                if node_list_copy[0].row == ref_row:
                    row.append(node_list_copy.pop(0))
                    [print(node) for node in row]

                else:
                    print("Appending row")
                    if ref_row % 2 == 0:
                        for node in row:
                            self.horizontal.append(node)
                    else:
                        row.reverse()
                        for node in row:
                            self.horizontal.append(node)
                    row = []
                    ref_row += 1

        for node_list in self.nodes:
            node_list_copy = node_list.copy()
            node_list_copy.sort(key=lambda x: x.col)

            row = []
            ref_col = 0

            while node_list_copy:
                node_list_copy.sort(key=lambda x: x.col)

                if node_list_copy[0].col == ref_col:
                    row.append(node_list_copy.pop(0))
                    [print(node) for node in row]

                else:
                    print("Appending row")
                    if ref_col % 2 == 0:
                        for node in row:
                            self.vertical.append(node)
                    else:
                        row.reverse()
                        for node in row:
                            self.vertical.append(node)
                    row = []
                    ref_col += 1


def main():
    g = Lawn_mover_grid()
    for node in g.horizontal:
        print(node)
    for node in g.vertical:
        print(node)


if __name__ == "__main__":
    main()
