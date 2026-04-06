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
