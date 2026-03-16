from shapely import Polygon, Point
import numpy as np
import geopandas as gpd
import matplotlib.pyplot as plt
from shapely.geometry import polygon


class Node:
    """Node class that will store potential data like unvisited, etc etc
    x and y should be integers with their accuracy in the milimieters, aka 1 meter would be x=1000 etc etc.
    """

    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

        self.visited = False


class Grid:
    """ "Grid class that will store the grid of Node, init will make the boundary using shapely"""

    def __init__(
        self,
        bounds: list[tuple] = [(1000, 0), (1000, 1000), (0, 1000), (0, 0)],
        spacing: float = 20,
    ) -> None:
        poly = Polygon(bounds)

        minx, miny, maxx, maxy = poly.bounds
        points = []

        for x in np.arange(minx, maxx, spacing):
            for y in np.arange(miny, maxy, spacing):
                p = Point(x, y)
                if poly.contains(p):
                    points.append(p)

        self.nodes = [Node(point.x, point.y) for point in points]

        # For plotting
        self.polygon = gpd.GeoDataFrame(geometry=[poly])
        self.points = gpd.GeoDataFrame(geometry=points)

    def show_plot(self) -> None:
        fig, ax = plt.subplots()

        self.polygon.boundary.plot(ax=ax, color="black", linewidth=2)
        self.points.plot(ax=ax, color="red", markersize=10)

        plt.show()


def main():
    grid = Grid()
    grid.show_plot()


if __name__ == "__main__":
    main()
