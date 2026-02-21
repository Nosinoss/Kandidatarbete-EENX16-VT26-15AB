import matplotlib.pyplot as plt
import random

class Graph:
    def __init__(self):
        self.nodes = {}    # Dict of "A": (x,y) coordinates
        self.edges = []

    def add_node(self, name, x, y):
        self.nodes[name] = (x, y)

    def add_edge(self, node_1, node_2):
        self.edges.append((node_1, node_2))

    def get_nodes(self):
        return self.nodes
    
    def get_edges(self):
        return self.edges
    
    def remove_random_edges(self, count = 10):
        if count > len(self.edges):
            raise ValueError("Not enough edges in the graph")

        removed = random.sample(self.edges, count)
        self.edges = [edge for edge in self.edges if edge not in removed]

    def plot(self):
        if not self.edges:
            raise ValueError("No edges")
        
        node_x = [coord[0] for coord in self.nodes.values()]
        node_y = [coord[1] for coord in self.nodes.values()]

        x_start,    y_start = zip(*(self.nodes[x] for x, y in self.edges))
        x_end,      y_end   = zip(*(self.nodes[y] for x, y in self.edges))

        plt.scatter(node_x, node_y)

        for xs, ys, xe, ye in zip(x_start, y_start, x_end, y_end):
            plt.plot([xs, xe], [ys, ye], color="b")


        plt.xlabel("X")
        plt.ylabel("Y")
        plt.title("Graph")
        plt.show()

if __name__ == "__main__":
    g = Graph()
    x_max = 10
    y_max = 10
    scaling_x = 5
    scaling_y = 5

    # Skapar noder och kanter i ett rutnät
    for x in range(x_max):
        for y in range(y_max):
            letter_index = y_max * x + y
            name = chr(65 + letter_index)

            g.add_node(name, scaling_x * x, scaling_y * y)

            if x > 0:
                bellow = chr(65 + y_max*(x - 1) + y)
                g.add_edge(bellow, name)

            if y > 0:
                left = chr(65 + y_max*(x) + (y - 1))
                g.add_edge(left, name)

    g.remove_random_edges(10)


    g.plot()