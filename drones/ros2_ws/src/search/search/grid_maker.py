import numpy as np
import polysplit as ps
from shapely import Polygon, Point
import json


import geopandas as gpd


class Node:
    """
    Node class that will store potential data like unvisited, etc etc
    x and y should be integers with their accuracy in the milimieters, aka 1 meter would be x=1000 etc etc.
    """

    def __init__(self, x: float, y: float, z: float, row: int, col: int) -> None:
        self.x = x
        self.y = y
        self.z = z

        self.row = row
        self.col = col

        self.visited = False

    def __str__(self) -> str:
        return (
            f"x: {self.x}, y: {self.y}, z: {self.z}, row: {self.row}, col: {self.col}"
        )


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
        grid_height: list[float] = [1.0, 1.0, 1.0, 1.0, 1.0],
        for_plotting=False,
    ) -> None:
        if len(grid_height) != num_regions:
            raise ValueError(
                "Lenght of grid_height must correspond to number of regions"
            )

        self.num_regions = num_regions
        self.spacing = spacing
        self.for_plotting = for_plotting

        polygon = Polygon(grid_shape)
        regions = ps.polysplit_main(polygon, num_regions)

        if for_plotting:
            self.polygon = polygon
            self.regions = regions

        node_point_list = []
        for region in regions:
            temp = []

            safe_region = region.buffer(-spacing / 2)
            if safe_region.is_empty:
                node_point_list.append([])
                continue

            minx, miny, maxx, maxy = safe_region.bounds

            for x in np.arange(minx, maxx, spacing):
                for y in np.arange(miny, maxy, spacing):
                    p = Point(int(x), int(y))
                    if safe_region.contains(p):
                        temp.append(p)
            node_point_list.append(temp)

        # Assigns all nodes to a row and col number, is seperate for each region, not global
        node_list = []
        for region_index, points in enumerate(node_point_list):
            temp = []
            node_prev_x = points[0].x
            node_prev_y = points[0].y
            row = 0
            col = 0
            for point in points:
                x = point.x
                y = point.y

                if x > node_prev_x:
                    col += 1
                if y > node_prev_y:
                    row += 1
                else:
                    row = 0

                node_prev_x = x
                node_prev_y = y

                temp.append(
                    Node(x=x, y=y, z=grid_height[region_index], row=row, col=col)
                )

            node_list.append(temp)

        self.nodes = node_list

    def get_quadrant_nodes(self, quadrant: int) -> list[Node]:
        return self.nodes[quadrant]

    def export_to_json(self) -> None:
        grid_dict = {}
        for quadrant_index, quadrant_points in enumerate(self.nodes):
            points = {}
            for point_index, point in enumerate(quadrant_points):
                points[point_index] = {
                    "x": point.x,
                    "y": point.y,
                    "z": point.z,
                    "row": point.row,
                    "col": point.col,
                }
            grid_dict[quadrant_index] = points
        with open(f"grids/points{str(len(grid_dict))}.json", "w") as file:
            file.write(json.dumps(grid_dict, indent=4))


def main():
    import matplotlib
    import matplotlib.pyplot as plt

    grid = Grid(for_plotting=True)
    grid.export_to_json()

    fig, ax = plt.subplots()

    num_regions = grid.num_regions
    cmap = matplotlib.colormaps.get_cmap("tab20")  # automatically scales colors

    for i in range(num_regions):
        points = [Point(node.x, node.y) for node in grid.get_quadrant_nodes(i)]

        gdf = gpd.GeoDataFrame(geometry=points)

        gdf.plot(ax=ax, color=cmap(i), markersize=5, label=f"Region {i}")

    ps.plot_polygon_and_regions(grid.polygon, grid.regions)

    ax.legend()
    plt.show()


if __name__ == "__main__":
    main()
