from typing import List
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import geopandas as gpd
import polysplit as ps
from shapely import Polygon, Point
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


class Grid:
    """
    Grid class that will store the grid of Node, init will make the boundary using shapely
    default values of grid_shape and spacing is relevant to our test location eventhallen chalmers, and dimensions of crazyflie 2.1+
    but should work for arbitrary polygon grid_shape and spacing
    """

    def __init__(
        self,
        grid_shape: list[tuple] = [(6000, 0), (6000, 4000), (0, 4000), (0, 0)],
        num_regions: int = 5,
        spacing=100,
    ) -> None:
        self.num_regions = num_regions
        self.spacing = spacing

        self.polygon = Polygon(grid_shape)
        self.regions = ps.polysplit_main(self.polygon, num_regions)

        node_list = []
        for region in self.regions:
            temp = []

            safe_region = region.buffer(-spacing / 2)
            if safe_region.is_empty:
                node_list.append([])
                continue

            minx, miny, maxx, maxy = safe_region.bounds

            for x in np.arange(minx, maxx, spacing):
                for y in np.arange(miny, maxy, spacing):
                    p = Point(int(x), int(y))
                    if safe_region.contains(p):
                        temp.append(p)
            node_list.append(temp)

        self.nodes = [
            [Node(point.x, point.y) for point in list_of_points]
            for list_of_points in node_list
        ]

    def get_num_regions(self) -> int:
        return self.num_regions

    def get_polygon(self) -> Polygon:
        return self.polygon

    def get_regions(self) -> list[Polygon]:
        return self.regions

    def get_quadrant_polygon(self, quadrant: int) -> Polygon:
        return self.regions[quadrant]

    def get_quadrant_nodes(self, quadrant: int) -> list[Node]:
        return self.nodes[quadrant]

    def export_to_json(self) -> None:
        grid_dict = {}
        for quadrant_index, quadrant_points in enumerate(self.nodes):
            points = {}
            for point_index, point in enumerate(quadrant_points):
                points[point_index] = {"x": point.x, "y": point.y}
            grid_dict[quadrant_index] = points
        with open(f"grids/points{str(len(grid_dict))}.json", "w") as file:
            file.write(json.dumps(grid_dict, indent=4))


def construct_grid_from_json(json_file: str = "grids/points5.json") -> List[list[Node]]:
    grid_dict = {}
    with open(json_file, "r") as file:
        grid_dict = json.load(file)
        return [
            [Node(point["x"], point["y"]) for point in quadrant.values()]
            for quadrant in grid_dict.values()
        ]


def main():
    grid = Grid()
    grid.export_to_json()

    fig, ax = plt.subplots()

    num_regions = grid.num_regions
    cmap = matplotlib.colormaps.get_cmap("tab20")  # automatically scales colors

    for i in range(num_regions):
        points = [Point(node.x, node.y) for node in grid.get_quadrant_nodes(i)]

        gdf = gpd.GeoDataFrame(geometry=points)

        gdf.plot(ax=ax, color=cmap(i), markersize=5, label=f"Region {i}")

    ps.plot_polygon_and_regions(grid.get_polygon(), grid.get_regions())

    ax.legend()
    plt.show()


if __name__ == "__main__":
    main()
