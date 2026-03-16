from shapely import Polygon, Point
import numpy as np
import geopandas as gpd
import matplotlib.pyplot as plt
from shapely.geometry import polygon


def main():
    poly = Polygon([(0, 0), (10, 2), (10, 6), (4, 8), (2, 5)])
    spacing = 0.5

    minx, miny, maxx, maxy = poly.bounds
    points = []

    for x in np.arange(minx, maxx, spacing):
        for y in np.arange(miny, maxy, spacing):
            p = Point(x, y)
            if poly.contains(p):
                points.append(p)

    polygon_gdf = gpd.GeoDataFrame(geometry=[poly])
    points_gdf = gpd.GeoDataFrame(geometry=points)

    fig, ax = plt.subplots()

    polygon_gdf.boundary.plot(ax=ax, color="black", linewidth=2)
    points_gdf.plot(ax=ax, color="red", markersize=10)

    plt.show()


if __name__ == "__main__":
    main()
