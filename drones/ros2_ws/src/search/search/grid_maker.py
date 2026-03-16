from shapely import Polygon, Point
import numpy as np
import geopandas as gpd
import matplotlib.pyplot as plt
import polysplit as ps


class Node:
    """Node class that will store potential data like unvisited, etc etc
    x and y should be integers with their accuracy in the milimieters, aka 1 meter would be x=1000 etc etc.
    """

    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

        self.visited = False


class Grid:
    """Grid class that will store the grid of Node, init will make the boundary using shapely
    default spacing is 8 mm more than the width of the crazyflie 2.1+
    """

    def __init__(
        self,
        grid_shape: list[tuple] = [(4000, 0), (4000, 4000), (0, 4000), (0, 0)],
        num_regions: int = 5,
        num_points_in_regions=50,
    ) -> None:
        self.num_regions = num_regions
        self.num_points_in_regions = num_points_in_regions

        self.polygon = Polygon(grid_shape)
        self.regions = ps.polysplit_main(
            self.polygon, num_regions, num_points_in_regions
        )

        node_list = []
        for region in self.regions:
            temp = []
            minx, miny, maxx, maxy = region.bounds
            spacing = np.sqrt(region.area / num_points_in_regions)
            for x in np.arange(minx, maxx, spacing):
                for y in np.arange(miny, maxy, spacing):
                    p = Point(x, y)
                    if region.contains(p):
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


def main():
    grid = Grid()
    poly = grid.get_polygon()
    # p = [Point(node.x, node.y) for node in grid.nodes]

    # polygon = gpd.GeoDataFrame(geometry=[poly])
    # points = gpd.GeoDataFrame(geometry=p)

    # fig, ax = plt.subplots()
    ps.polysplit_main(
        poly, k=grid.num_regions, num_points=grid.num_points_in_regions, plot=True
    )

    # polygon.boundary.plot(ax=ax, color="black", linewidth=2)
    # points.plot(ax=ax, color="red", markersize=10)

    # print(regions)
    # plt.show()


if __name__ == "__main__":
    main()
