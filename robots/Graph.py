import matplotlib.pyplot as plt
import random

class Graph:
    def __init__(self):
        self.nodes = {}     # Dict of "A": (x,y) coordinates
        self.edges = []     # List ("Start", "END", Weight)

    def add_node(self, name, x, y):
        self.nodes[name] = (x, y)
        return None

    def add_edge(self, node_1, node_2, weight):
        self.edges.append((node_1, node_2, weight))
        return None
    
    def get_node(self, name):
        return self.nodes[name]

    def get_nodes(self):
        return self.nodes
    
    def get_edges(self):
        return self.edges
      
    def remove_random_edges(self, count = 10):
        if count > len(self.edges):
            raise ValueError("Not enough edges in the graph")

        removed = random.sample(self.edges, count)
        self.edges = [edge for edge in self.edges if edge not in removed]

    def get_neighbors(self, node):
        neighbors = []
        for start, end, weight in self.edges:
            if start == node:
                neighbors.append((end, weight))
            elif end == node:
                neighbors.append((start, weight))
        return neighbors
    
    def heuristic(self, node, goal):
        x1, y1 = self.nodes[node]
        x2, y2 = self.nodes[goal]
        return abs(x1 - x2) + abs(y1 - y2)
    
    def reconstruct_path(self, came_from, current):
        path = [current]
        while current in came_from:
            current = came_from[current]
            path.append(current)
        path.reverse()
        return path

    def aStar(self, start: int, goal: int):
        open_set = {start}
        came_from = {}

        g_score = {node: float("inf") for node in self.nodes}
        g_score[start] = 0

        f_score = {node: float("inf") for node in self.nodes}
        f_score[start] = self.heuristic(start, goal)

        while open_set:
            current = min(open_set, key=lambda n: f_score[n])

            if current == goal:
                return self.reconstruct_path(came_from, current)

            open_set.remove(current)

            for neighbor, cost in self.get_neighbors(current):
                tentative_g = g_score[current] + cost

                if tentative_g < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g
                    f_score[neighbor] = tentative_g + self.heuristic(neighbor, goal)
                    open_set.add(neighbor)
        print("No path found")
        return None

    def plot_graph(self):
        if not self.edges:
            raise ValueError("No edges")
        
        node_x_pos = [coord[0] for coord in self.nodes.values()]
        node_y_pos = [coord[1] for coord in self.nodes.values()]

        x_start,    y_start = zip(*(self.nodes[node_1] for node_1, node_2, w in self.edges))
        x_end,      y_end   = zip(*(self.nodes[node_2] for node_1, node_2, w in self.edges))
        weight              = [w                       for node_1, node_2, w in self.edges]

        plt.scatter(node_x_pos, node_y_pos, s = 50, zorder=2)

        for xs, ys, xe, ye, w in zip(x_start, y_start, x_end, y_end, weight):
            plt.plot([xs, xe], [ys, ye], color="b", linewidth = (w + 2)/2, zorder=1)

        plt.xlabel("X")
        plt.ylabel("Y")
        plt.title("Graph")
        plt.show()



def create_graph(g):
    x_max_nodes = 50
    y_max_nodes = 10
    scaling_x = 5
    scaling_y = 5

    # Skapar noder och kanter i ett rutnät
    for x in range(x_max_nodes):
        for y in range(y_max_nodes):
            letter_index = y_max_nodes * x + y
            name = letter_index

            # Skapar noder
            g.add_node(name, scaling_x * x, scaling_y * y)
            
            # Skapar kanter:
            if x > 0:
                bellow =  y_max_nodes*(x - 1) + y
                g.add_edge(bellow, name, random.randint(1,6))

            if y > 0:
                left = y_max_nodes*(x) + (y - 1)
                g.add_edge(left, name, random.randint(1,6))
        
    # Gör grafen mer random
    g.remove_random_edges(int(x_max_nodes*y_max_nodes/2))
    return None

def plot_path(g):
    if path is not None:
        x = []
        y = []

        for node in path:
            (xs, ys) = g.get_node(node)
            x.append(xs)
            y.append(ys)
            plt.scatter(x, y, color='red', s=50, zorder=3)

def colition(self, path):
    return None
    #Kolla om kolition riskeras med annan AGV
    # For alla AGV
        #If AGV[i] har updrag och inte nubvarande agv.
            #Se om path och AGV[i] riskerar at kolodera, om ja och inte kört mer än 10 gånger(risk att fastna i oändlig lop i små system).
                #Blokera dolda/edge temporärt (öka edge vikt till inf) och kör algoritm igen. Ändra den AGV med lägst prioritet. 

            #om Nej return path
            #ta bort tillagda vikter. (ursprungsvikt)
    


if __name__ == "__main__":
    g = Graph()
    create_graph(g)
    path = g.aStar(0, random.randint(0, 500))
    plot_path(g)
    g.plot_graph()