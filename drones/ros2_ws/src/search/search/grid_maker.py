from shapely import Polygon, Point
import numpy as np
import geopandas as gpd
import matplotlib.pyplot as plt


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
        bounds: list[tuple] = [(4000, 0), (4000, 4000), (0, 4000), (0, 0)],
        spacing: int = 100,
    ) -> None:
        poly = Polygon(bounds)

        minx, miny, maxx, maxy = poly.bounds
        points = []

        for x in np.arange(minx, maxx, spacing):
            for y in np.arange(miny, maxy, spacing):
                p = Point(x, y)
                if poly.contains(p):
                    points.append(p)

        self.polygon = poly
        self.nodes = [Node(point.x, point.y) for point in points]


def main():
    grid = Grid()
    poly = grid.polygon
    polygon = gpd.GeoDataFrame(geometry=[poly])
    p = [Point(node.x, node.y) for node in grid.nodes]
    points = gpd.GeoDataFrame(geometry=p)

    fig, ax = plt.subplots()

    polygon.boundary.plot(ax=ax, color="black", linewidth=2)
    points.plot(ax=ax, color="red", markersize=10)

    plt.show()


if __name__ == "__main__":
    main()
